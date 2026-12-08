"""
withU mobile 毎日ポイント自動取得スクリプト (Playwright版)

  1) ログイン
  2) トップの「POINT GET」を押す            (+10pt)
  3) ミニゲーム(神経衰弱)を自動でクリア    (+15pt)
  4) マイページのスクリーンショットを保存

準備:
    pip install playwright
    playwright install chromium

環境変数:
    WITHU_ID   ログイン用メールアドレス
    WITHU_PW   パスワード

実行: python withu_daily.py
"""
import os
import sys
import logging
from datetime import datetime
from playwright.sync_api import sync_playwright, TimeoutError as PWTimeout

BASE = "https://m.niziu.com/s/n121"
LOGIN_URL = f"{BASE}/login?ima=0328"
TOP_URL = f"{BASE}/?ima=5213"
GAME_URL = f"{BASE}/lot/matching"
MYPAGE_URL = f"{BASE}/mypage"

DIR = os.path.dirname(os.path.abspath(__file__))
logging.basicConfig(
    filename=os.path.join(DIR, "withu_daily.log"),
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    encoding="utf-8",
)

# ゲームページの変数 cards (各カードに .number が入っている) を使い、
# 同じ番号のペアを順番にめくる。めくった後の判定待ち(500ms)を考慮して間隔を空ける。
SOLVER_JS = """
async () => {
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const groups = {};
  cards.forEach(c => { (groups[c.number] = groups[c.number] || []).push(c); });
  for (const pair of Object.values(groups)) {
    pair[0].click();
    await sleep(150);
    pair[1].click();
    await sleep(700);
  }
}
"""


def snap(page, name):
    page.screenshot(path=os.path.join(DIR, name), full_page=True)


def dismiss_cookie_banner(page):
    """OneTrustのCookie同意バナーが出ていれば閉じる"""
    try:
        btn = page.locator("#onetrust-accept-btn-handler")
        if btn.count() > 0 and btn.first.is_visible():
            btn.first.click()
    except Exception:
        pass


def login(page, user_id, password):
    page.goto(LOGIN_URL)
    dismiss_cookie_banner(page)
    page.fill("#form input[type='email']", user_id)
    page.fill("#form input[type='password']", password)
    page.wait_for_selector("#SaveAccount:not([disabled])")  # Vueが有効化するのを待つ
    page.click("#SaveAccount")
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(2000)
    logging.info("ログイン後のURL: %s", page.url)

    # 成功判定: 「ログイン成功」画面、またはトップに移動してログアウトリンクがあるか
    ok = "ログイン成功" in page.content()
    if not ok:
        page.goto(TOP_URL)
        page.wait_for_load_state("networkidle")
        ok = page.locator("a[href*='/logout']").count() > 0
    if not ok:
        snap(page, "login_failed.png")
        try:
            msg = page.locator(".form_error_text, .error").all_inner_texts()
            logging.info("画面のエラー表示: %s", [m for m in msg if m.strip()])
        except Exception:
            pass
        raise RuntimeError(
            f"ログインに失敗しました (login_failed.png を確認) URL={page.url}"
        )
    logging.info("ログイン成功")


def get_daily_point(page):
    page.goto(TOP_URL)
    dismiss_cookie_banner(page)
    page.click(".top_cube .getbtn a")
    page.wait_for_load_state("networkidle")
    snap(page, "point_result.png")
    logging.info("POINT GET ページへ遷移: %s", page.url)


def play_game(page):
    page.goto(GAME_URL)
    dismiss_cookie_banner(page)
    try:
        page.wait_for_function(
            "typeof cards !== 'undefined' && cards.length === 18", timeout=10000
        )
    except PWTimeout:
        # 本日プレイ済みなどでゲームが表示されない場合
        snap(page, "game_unavailable.png")
        logging.info("ゲームが開始できませんでした(本日プレイ済みの可能性)")
        return

    page.evaluate(SOLVER_JS)
    # クリア演出(約2秒)後に結果画面が表示される
    page.wait_for_selector("#gameresult", state="visible", timeout=15000)
    # ポイント付与ページ(iframe)の読み込み完了を待つ
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(2000)
    snap(page, "game_result.png")
    logging.info("ゲームクリア")


def run():
    user_id = os.environ.get("WITHU_ID")
    password = os.environ.get("WITHU_PW")
    if not user_id or not password:
        raise RuntimeError("環境変数 WITHU_ID / WITHU_PW を設定してください")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            viewport={"width": 390, "height": 844},
            user_agent=(
                "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) "
                "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 "
                "Mobile/15E148 Safari/604.1"
            ),
        )
        page = context.new_page()
        page.set_default_timeout(20000)

        try:
            login(page, user_id, password)
            get_daily_point(page)
            play_game(page)

            page.goto(MYPAGE_URL)
            page.wait_for_load_state("networkidle")
            snap(page, "mypage.png")
        except PWTimeout:
            snap(page, "error_timeout.png")
            logging.exception("タイムアウト")
            raise
        except Exception:
            snap(page, "error.png")
            logging.exception("エラー")
            raise
        finally:
            browser.close()


if __name__ == "__main__":
    try:
        run()
        print(f"[{datetime.now()}] 完了")
    except Exception as e:
        print(f"[{datetime.now()}] 失敗: {e}", file=sys.stderr)
        sys.exit(1)
