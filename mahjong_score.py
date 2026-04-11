import streamlit as st
from dataclasses import dataclass


@dataclass
class ScoreResult:
    han: int
    fu: int
    is_dealer: bool
    win_type: str
    base_points: int
    total_points: int
    payment_detail: str
    yaku_level: str


class MahjongScoreCalculator:
    """
    Mリーグ想定の麻雀点数計算クラス
    まずは「符」「翻」「親/子」「ロン/ツモ」から点数を計算する
    """

    def calculate(self, fu: int, han: int, is_dealer: bool, win_type: str) -> ScoreResult:
        self._validate_inputs(fu, han, win_type)

        yaku_level, base_points = self._calculate_base_points(fu, han)

        if win_type == "ron":
            total_points, payment_detail = self._calculate_ron_points(base_points, is_dealer)
        else:
            total_points, payment_detail = self._calculate_tsumo_points(base_points, is_dealer)

        return ScoreResult(
            han=han,
            fu=fu,
            is_dealer=is_dealer,
            win_type=win_type,
            base_points=base_points,
            total_points=total_points,
            payment_detail=payment_detail,
            yaku_level=yaku_level,
        )

    def _validate_inputs(self, fu: int, han: int, win_type: str) -> None:
        # 翻数は1以上である必要がある
        if han <= 0:
            raise ValueError("翻数は1以上で入力してください。")

        # 符も1以上である必要がある
        if fu <= 0:
            raise ValueError("符は1以上で入力してください。")

        # 和了方法は ron または tsumo のみ許可
        if win_type not in ("ron", "tsumo"):
            raise ValueError("win_type は 'ron' または 'tsumo' を指定してください。")

    def _calculate_base_points(self, fu: int, han: int) -> tuple[str, int]:
        """
        基本点を計算する
        通常は 符 × 2^(翻+2)
        ただし満貫以上は固定値を返す
        """

        # 数え役満
        if han >= 13:
            return "数え役満", 8000

        # 三倍満
        if han >= 11:
            return "三倍満", 6000

        # 倍満
        if han >= 8:
            return "倍満", 4000

        # 跳満
        if han >= 6:
            return "跳満", 3000

        # 満貫条件
        if han == 5:
            return "満貫", 2000
        if han == 4 and fu >= 40:
            return "満貫", 2000
        if han == 3 and fu >= 70:
            return "満貫", 2000

        # 通常手の基本点
        base_points = fu * (2 ** (han + 2))

        # 念のため上限確認
        if base_points >= 2000:
            return "満貫", 2000

        return "通常手", base_points

    def _round_up_to_100(self, value: int) -> int:
        # 100点単位に切り上げる
        return ((value + 99) // 100) * 100

    def _calculate_ron_points(self, base_points: int, is_dealer: bool) -> tuple[int, str]:
        """
        ロン和了の点数計算
        親: 基本点 × 6
        子: 基本点 × 4
        """
        multiplier = 6 if is_dealer else 4
        total = self._round_up_to_100(base_points * multiplier)
        return total, f"ロン: {total}点"

    def _calculate_tsumo_points(self, base_points: int, is_dealer: bool) -> tuple[int, str]:
        """
        ツモ和了の点数計算
        親ツモ: 全員が基本点×2
        子ツモ: 親が基本点×2、子が基本点×1
        """
        if is_dealer:
            each_payment = self._round_up_to_100(base_points * 2)
            total = each_payment * 3
            return total, f"{each_payment}点オール"

        child_payment = self._round_up_to_100(base_points)
        dealer_payment = self._round_up_to_100(base_points * 2)
        total = child_payment * 2 + dealer_payment
        return total, f"子 {child_payment}点 / 親 {dealer_payment}点"


# -----------------------------
# Streamlit画面部分
# -----------------------------

st.set_page_config(
    page_title="麻雀点数計算アプリ",
    page_icon="🀄",
    layout="centered"
)

st.title("🀄 麻雀点数計算アプリ")
st.write("Mリーグ想定の麻雀点数計算アプリです。")
st.write("符・翻・親子・ロン/ツモを入力すると、和了点を計算します。")

st.markdown("---")

# 入力欄を2列で表示
col1, col2 = st.columns(2)

with col1:
    # 符を入力
    fu = st.number_input(
        "符",
        min_value=20,
        max_value=110,
        value=30,
        step=10
    )

    # 翻を入力
    han = st.number_input(
        "翻",
        min_value=1,
        max_value=13,
        value=3,
        step=1
    )

with col2:
    # 親か子かを選択
    player_type = st.radio(
        "親 / 子",
        options=["子", "親"]
    )

    # ロンかツモかを選択
    win_type_label = st.radio(
        "和了方法",
        options=["ロン", "ツモ"]
    )

# 計算用に値を変換
is_dealer = player_type == "親"
win_type = "ron" if win_type_label == "ロン" else "tsumo"

calculator = MahjongScoreCalculator()

# ボタンが押されたら計算
if st.button("点数を計算する"):
    try:
        result = calculator.calculate(
            fu=int(fu),
            han=int(han),
            is_dealer=is_dealer,
            win_type=win_type
        )

        st.markdown("---")
        st.subheader("計算結果")

        st.success(f"総打点: {result.total_points}点")

        st.write(f"**打点区分:** {result.yaku_level}")
        st.write(f"**基本点:** {result.base_points}")
        st.write(f"**親/子:** {'親' if result.is_dealer else '子'}")
        st.write(f"**和了方法:** {'ロン' if result.win_type == 'ron' else 'ツモ'}")
        st.write(f"**支払い詳細:** {result.payment_detail}")

    except ValueError as e:
        st.error(f"入力エラー: {e}")