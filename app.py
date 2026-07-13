#カレンダーの中に支出を日ごとに書き、指定した日の推定残金を確認できる

#calendarモジュールを読み込む
import calendar 
#今日の日付を取得
from datetime import date
#FlaskとHTMLを使えるようにする
from flask import Flask, render_template, request,redirect, url_for
from flask_sqlalchemy import SQLAlchemy
#Flaskアプリを作る
app = Flask(__name__)
#dbの設定
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///expense.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)
class Expense(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.String(20))
    price = db.Column(db.Integer)
    memo = db.Column(db.String(100))

#dbを作る
with app.app_context():
    db.create_all()




#あるURLにアクセスされた際、対応するhtmlを表示
@app.route("/")
def index():
    today = date.today()
    year = today.year
    month = today.month
    #カレンダーをリストで作成
    cal = calendar.monthcalendar(year,month)
    #expensesに登録済みのデータをすべて読み込み
    expenses = Expense.query.all()
    #合計金額を表示
    total = 0
    for expense in expenses:
        total += expense.price
    #index.htmlを表示し、year,month,calを送る
    return render_template(
        "index.html",
        year=year,
        month=month,
        cal=cal,
        expenses=expenses,
        total=total
        )

@app.route("/add",  methods=["GET", "POST"])
def add():
    #登録ボタンでここに帰る
    if request.method == "POST":

        date = request.form["date"]
        price = request.form["price"]
        memo = request.form["memo"]

        expense = Expense(
            date=date,
            price=price,
            memo=memo
        )

        db.session.add(expense)
        db.session.commit()

        return redirect(url_for("add", date=date))
    
    date = request.args.get("date")
    expenses = Expense.query.filter_by(date=date).all()
    return render_template(
        "add.html",
        date=date,
        expenses=expenses
    )
#削除用　idをURLから受け取る
@app.route("/delete/<int:id>")
#idに受け取ったidが入る
def delete(id):
    #一致するidを探し、なければ404エラー
    expense = Expense.query.get_or_404(id)
    #idのものをdbから削除
    db.session.delete(expense)
    db.session.commit()
    #画面を更新
    return redirect(url_for("index"))
#自分自身を実行したときにデバッグ
if __name__ == "__main__":
    app.run(debug=True)

