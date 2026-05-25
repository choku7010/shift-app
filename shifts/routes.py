from flask import (Blueprint, render_template, redirect, url_for,
                   flash, request, jsonify)
from flask_login import login_required, current_user
from models import db, ShiftWish, User
from shifts.forms import WishForm
from sqlalchemy import func
import json

shifts_bp = Blueprint("shifts", __name__, template_folder="../templates/shifts")

# ------------------------------------------------------------------ #
#  カレンダー（希望収集）
# ------------------------------------------------------------------ #
@shifts_bp.route("/calendar")
@login_required
def calendar():
    wishes = ShiftWish.query.filter_by(user_id=current_user.id).all()
    events = [w.to_fullcalendar_event() for w in wishes]
    return render_template("calendar.html", events_json=json.dumps(events))


@shifts_bp.route("/wish/save", methods=["POST"])
@login_required
def wish_save():
    """Ajax: 希望の新規登録・更新"""
    data = request.get_json()
    date       = data.get("date")
    start_time = data.get("start_time")
    end_time   = data.get("end_time")
    note       = data.get("note", "")

    if not all([date, start_time, end_time]):
        return jsonify({"ok": False, "msg": "入力値が不足しています"}), 400
    if start_time >= end_time:
        return jsonify({"ok": False, "msg": "終了時刻は開始時刻より後にしてください"}), 400

    wish = ShiftWish.query.filter_by(user_id=current_user.id, date=date).first()
    if wish:
        wish.start_time = start_time
        wish.end_time   = end_time
        wish.note       = note
    else:
        wish = ShiftWish(user_id=current_user.id, date=date,
                         start_time=start_time, end_time=end_time, note=note)
        db.session.add(wish)
    db.session.commit()
    return jsonify({"ok": True, "event": wish.to_fullcalendar_event()})


@shifts_bp.route("/wish/delete", methods=["POST"])
@login_required
def wish_delete():
    """Ajax: 希望の削除"""
    data = request.get_json()
    wish_id = data.get("id")
    wish = ShiftWish.query.get(wish_id)
    if not wish or wish.user_id != current_user.id:
        return jsonify({"ok": False, "msg": "削除できません"}), 403
    db.session.delete(wish)
    db.session.commit()
    return jsonify({"ok": True})


# ------------------------------------------------------------------ #
#  シフト表（社員向け）
# ------------------------------------------------------------------ #
@shifts_bp.route("/admin")
@login_required
def shift_admin():
    if not current_user.is_staff:
        flash("社員のみ閲覧できます。", "danger")
        return redirect(url_for("shifts.calendar"))

    # クエリパラメータで表示月を切り替え可能（デフォルト：今月）
    from datetime import date
    year  = request.args.get("year",  type=int, default=date.today().year)
    month = request.args.get("month", type=int, default=date.today().month)

    # その月の全希望を取得
    prefix = f"{year:04d}-{month:02d}"
    wishes = (ShiftWish.query
              .join(User)
              .filter(ShiftWish.date.like(f"{prefix}%"))
              .order_by(ShiftWish.date, User.role, User.username)
              .all())

    # 日付ごとにグループ化 { date_str: {"staff": [...], "part": [...]} }
    from collections import defaultdict
    grouped = defaultdict(lambda: {"staff": [], "part": []})
    for w in wishes:
        key = "staff" if w.user.is_staff else "part"
        grouped[w.date][key].append(w)

    return render_template("shift_admin.html",
                           grouped=dict(grouped),
                           year=year, month=month)


# ------------------------------------------------------------------ #
#  シフト表（アルバイト向け）自分の希望一覧
# ------------------------------------------------------------------ #
@shifts_bp.route("/my")
@login_required
def shift_my():
    from datetime import date
    year  = request.args.get("year",  type=int, default=date.today().year)
    month = request.args.get("month", type=int, default=date.today().month)
    prefix = f"{year:04d}-{month:02d}"
    wishes = (ShiftWish.query
              .filter_by(user_id=current_user.id)
              .filter(ShiftWish.date.like(f"{prefix}%"))
              .order_by(ShiftWish.date)
              .all())
    return render_template("shift_my.html",
                           wishes=wishes, year=year, month=month)


# ------------------------------------------------------------------ #
#  集計
# ------------------------------------------------------------------ #
@shifts_bp.route("/summary")
@login_required
def summary():
    if not current_user.is_staff:
        flash("社員のみ閲覧できます。", "danger")
        return redirect(url_for("shifts.calendar"))

    from datetime import date
    year  = request.args.get("year",  type=int, default=date.today().year)
    month = request.args.get("month", type=int, default=date.today().month)
    prefix = f"{year:04d}-{month:02d}"

    users  = User.query.order_by(User.role, User.username).all()
    wishes = (ShiftWish.query
              .filter(ShiftWish.date.like(f"{prefix}%"))
              .all())

    # ユーザーごとの合計時間を計算
    def calc_hours(wish_list):
        total = 0.0
        for w in wish_list:
            sh, sm = map(int, w.start_time.split(":"))
            eh, em = map(int, w.end_time.split(":"))
            total += (eh + em / 60) - (sh + sm / 60)
        return round(total, 2)

    summary_data = []
    for u in users:
        uw = [w for w in wishes if w.user_id == u.id]
        summary_data.append({
            "user":   u,
            "count":  len(uw),
            "hours":  calc_hours(uw),
        })

    return render_template("summary.html",
                           summary_data=summary_data,
                           year=year, month=month)


# ------------------------------------------------------------------ #
#  通知文生成
# ------------------------------------------------------------------ #
@shifts_bp.route("/notification")
@login_required
def notification():
    if not current_user.is_staff:
        flash("社員のみ閲覧できます。", "danger")
        return redirect(url_for("shifts.calendar"))

    from datetime import date
    year  = request.args.get("year",  type=int, default=date.today().year)
    month = request.args.get("month", type=int, default=date.today().month)
    prefix = f"{year:04d}-{month:02d}"

    users  = User.query.order_by(User.role, User.username).all()
    wishes = (ShiftWish.query
              .filter(ShiftWish.date.like(f"{prefix}%"))
              .order_by(ShiftWish.date)
              .all())

    lines = [f"【{year}年{month}月 シフトのお知らせ】\n"]
    for u in users:
        uw = [w for w in wishes if w.user_id == u.id]
        if not uw:
            continue
        role_label = "社員" if u.is_staff else "アルバイト"
        lines.append(f"▶ {u.username}（{role_label}）")
        for w in uw:
            lines.append(f"　{w.date}  {w.start_time}〜{w.end_time}"
                         + (f"  [{w.note}]" if w.note else ""))
        lines.append("")
    lines.append("ご不明な点はリーダーまでご連絡ください。")
    message = "\n".join(lines)

    return render_template("notification.html",
                           message=message, year=year, month=month)
