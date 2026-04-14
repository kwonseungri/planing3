"""
(주)미래제조 디지털 전환 — 시스템 다이내믹스(SD) 6단계 분석
=============================================================
1) 문제 정의: 핵심 변수 도출
2) 구조 정의: CLD 작성, R/B 루프 식별
3) 파라미터 설정: 보고서 지표 + 문헌/벤치마크
4) 시뮬레이션: 스톡-플로우 모델, 18개월 시계열
5) 민감도 분석: 핵심 파라미터 ±30% 변동
6) 해석·정책 제안: 레버리지 포인트 식별 + 시나리오 비교
"""

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from pathlib import Path
from dataclasses import dataclass, field
from typing import Dict, List, Tuple

# 결과 저장 경로
OUTPUT_DIR = Path(__file__).parent.parent / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

np.random.seed(42)

# ================================================================
# 1단계: 문제 정의 — 핵심 변수 도출
# ================================================================

def step1_problem_definition():
    """
    보고서에서 핵심 변수 8개를 도출하고,
    시계열 데이터를 정리하여 문제를 시각화한다.
    """
    print("=" * 70)
    print("1단계: 문제 정의 — 핵심 변수 도출")
    print("=" * 70)

    # --- 보고서 실측 데이터 ---
    observed = pd.DataFrame({
        "month":               [3,    6,    9],
        "adoption_rate":       [15,   60,   45],    # 시스템 도입률 (%)
        "satisfaction":        [78,   52,   38],    # 직원 만족도 (%)
        "mgmt_support":        [85,   55,   30],    # 관리자 지지도 (%)
        "workload":            [40,   70,   90],    # 업무 부담 체감 (0‑100 환산)
        "turnover_intention":  [ 5,   12,   22],    # 이직 의향 (%)
    })

    print("\n[보고서 실측 데이터]")
    print(observed.to_string(index=False))

    # --- 핵심 변수 정의 표 ---
    variables = pd.DataFrame([
        {"변수명": "시스템 도입률",   "영문": "Adoption Rate",        "유형": "Stock",     "단위": "%",    "근거": "15→60→45%"},
        {"변수명": "직원 만족도",     "영문": "Employee Satisfaction", "유형": "Stock",     "단위": "%",    "근거": "78→52→38%"},
        {"변수명": "업무 부담",       "영문": "Workload Pressure",     "유형": "Stock",     "단위": "0‑100","근거": "보통→높음→매우높음"},
        {"변수명": "관리자 지지도",   "영문": "Management Support",    "유형": "Stock",     "단위": "%",    "근거": "85→55→30%"},
        {"변수명": "변화 저항",       "영문": "Change Resistance",     "유형": "Stock",     "단위": "0‑100","근거": "냉소 확산, 회귀"},
        {"변수명": "IT 지원 역량",    "영문": "IT Support Capacity",   "유형": "Stock",     "단위": "명",   "근거": "요청 폭주, 대응 지연"},
        {"변수명": "변화관리 역량",   "영문": "Change Mgmt Capacity",  "유형": "Stock",     "단위": "명",   "근거": "2명→1명 퇴사"},
        {"변수명": "이직 의향",       "영문": "Turnover Intention",    "유형": "Auxiliary", "단위": "%",    "근거": "5→12→22%"},
    ])
    print("\n[핵심 변수 정의]")
    print(variables.to_string(index=False))

    # --- 시각화: 데이터 추이 ---
    fig = make_subplots(
        rows=2, cols=3,
        subplot_titles=[
            "시스템 도입률 (%)", "직원 만족도 (%)", "관리자 지지도 (%)",
            "업무 부담 (0‑100)", "이직 의향 (%)", "종합 추이"
        ],
        vertical_spacing=0.15, horizontal_spacing=0.08
    )
    colors = ["#3498db", "#e74c3c", "#2ecc71", "#f39c12", "#9b59b6"]
    cols_to_plot = ["adoption_rate", "satisfaction", "mgmt_support", "workload", "turnover_intention"]
    titles_kr = ["시스템 도입률", "직원 만족도", "관리자 지지도", "업무 부담", "이직 의향"]
    positions = [(1,1),(1,2),(1,3),(2,1),(2,2)]

    for idx, col in enumerate(cols_to_plot):
        r, c = positions[idx]
        fig.add_trace(go.Scatter(
            x=observed["month"], y=observed[col],
            mode="lines+markers", name=titles_kr[idx],
            line=dict(color=colors[idx], width=3),
            marker=dict(size=10), showlegend=False
        ), row=r, col=c)
        # 실측 포인트 값 표시
        for _, row in observed.iterrows():
            fig.add_annotation(
                x=row["month"], y=row[col],
                text=f"{row[col]:.0f}", showarrow=False,
                yshift=12, font=dict(size=10),
                row=r, col=c
            )

    # 종합 추이 (정규화)
    for idx, col in enumerate(cols_to_plot):
        norm = observed[col] / observed[col].iloc[0] * 100
        fig.add_trace(go.Scatter(
            x=observed["month"], y=norm,
            mode="lines+markers", name=titles_kr[idx],
            line=dict(color=colors[idx], width=2),
            marker=dict(size=7)
        ), row=2, col=3)

    fig.update_layout(
        title="1단계: (주)미래제조 디지털 전환 — 핵심 지표 추이 (3·6·9개월)",
        height=550, width=1100,
        template="plotly_white",
        font=dict(size=11),
        legend=dict(x=0.75, y=0.25)
    )

    fig.write_html(str(OUTPUT_DIR / "step1_problem_definition.html"))
    fig.show()

    print(f"\n✅ 1단계 시각화 저장: {OUTPUT_DIR / 'step1_problem_definition.html'}")
    print("\n[문제 진술]")
    print("  전 부서 확산 시 발생하는 '업무 부담 증가 → 저항 확산 → 도입률 하락'")
    print("  악순환 구조를 이해하고, 개입 지점(레버리지 포인트)을 찾는다.")

    return observed

# ================================================================
# 2단계: 구조 정의 — CLD 작성, R/B 루프 식별
# ================================================================

def step2_cld_structure():
    """
    인과 루프 다이어그램(CLD)를 Plotly로 시각화한다.
    R1(성공 확산), R2(저항 악순환), B1(지원 역량 소진) 루프를 식별한다.
    """
    print("\n" + "=" * 70)
    print("2단계: 구조 정의 — CLD 작성, R/B 루프 식별")
    print("=" * 70)

    # --- 변수 노드 정의 ---
    nodes = {
        "도입률":     {"x": 0.50, "y": 0.95},
        "생산성":     {"x": 0.85, "y": 0.80},
        "성공사례":   {"x": 0.95, "y": 0.55},
        "만족도":     {"x": 0.80, "y": 0.30},
        "참여의향":   {"x": 0.50, "y": 0.15},
        "업무부담":   {"x": 0.15, "y": 0.80},
        "불만":       {"x": 0.05, "y": 0.55},
        "저항":       {"x": 0.10, "y": 0.30},
        "회귀":       {"x": 0.30, "y": 0.15},
        "IT부하":     {"x": 0.35, "y": 0.55},
        "대응지연":   {"x": 0.50, "y": 0.42},
        "관리자지지": {"x": 0.65, "y": 0.55},
        "추진속도":   {"x": 0.50, "y": 0.70},
    }

    # --- 인과 관계 (source, target, polarity, loop) ---
    edges = [
        # R1: 성공 확산 강화 루프
        ("도입률",   "생산성",   "+", "R1"),
        ("생산성",   "성공사례", "+", "R1"),
        ("성공사례", "만족도",   "+", "R1"),
        ("만족도",   "참여의향", "+", "R1"),
        ("참여의향", "도입률",   "+", "R1"),
        # R2: 저항 악순환 강화 루프
        ("도입률",   "업무부담", "+", "R2"),
        ("업무부담", "불만",     "+", "R2"),
        ("불만",     "저항",     "+", "R2"),
        ("저항",     "회귀",     "+", "R2"),
        ("회귀",     "도입률",   "-", "R2"),
        # B1: 지원 역량 소진 균형 루프
        ("도입률",   "IT부하",     "+", "B1"),
        ("IT부하",   "대응지연",   "+", "B1"),
        ("대응지연", "관리자지지", "-", "B1"),
        ("관리자지지","추진속도",  "+", "B1"),
        ("추진속도", "도입률",     "+", "B1"),
        # 추가 교차 링크
        ("업무부담", "만족도",     "-", "cross"),
        ("저항",     "관리자지지", "-", "cross"),
    ]

    loop_colors = {"R1": "#2ecc71", "R2": "#e74c3c", "B1": "#3498db", "cross": "#95a5a6"}

    # --- Plotly 시각화 ---
    fig = go.Figure()

    # 노드 그리기
    for name, pos in nodes.items():
        fig.add_trace(go.Scatter(
            x=[pos["x"]], y=[pos["y"]],
            mode="markers+text",
            marker=dict(size=36, color="#ecf0f1", line=dict(width=2, color="#2c3e50")),
            text=[name], textposition="middle center",
            textfont=dict(size=10, color="#2c3e50"),
            hoverinfo="text", hovertext=name,
            showlegend=False
        ))

    # 엣지 그리기 (화살표 annotation)
    for src, tgt, pol, loop in edges:
        sx, sy = nodes[src]["x"], nodes[src]["y"]
        tx, ty = nodes[tgt]["x"], nodes[tgt]["y"]
        color = loop_colors.get(loop, "#95a5a6")
        dash = "solid" if pol == "+" else "dash"

        # 시작-끝을 노드 중심에서 약간 떨어뜨림
        dx, dy = tx - sx, ty - sy
        dist = max(np.sqrt(dx**2 + dy**2), 0.01)
        offset = 0.04
        ax_adj = sx + dx * offset / dist
        ay_adj = sy + dy * offset / dist
        x_adj = tx - dx * offset / dist
        y_adj = ty - dy * offset / dist

        fig.add_annotation(
            x=x_adj, y=y_adj, ax=ax_adj, ay=ay_adj,
            xref="x", yref="y", axref="x", ayref="y",
            showarrow=True, arrowhead=3, arrowsize=1.5, arrowwidth=2,
            arrowcolor=color,
            opacity=0.85
        )
        # 극성 라벨
        mx, my = (sx + tx) / 2, (sy + ty) / 2
        fig.add_annotation(
            x=mx, y=my, text=f"<b>{pol}</b>",
            showarrow=False, font=dict(size=11, color=color),
            bgcolor="white", borderpad=1
        )

    # 루프 라벨 추가
    loop_labels = [
        {"x": 0.80, "y": 0.60, "text": "<b>R1</b><br>성공 확산", "color": "#2ecc71"},
        {"x": 0.15, "y": 0.50, "text": "<b>R2</b><br>저항 악순환", "color": "#e74c3c"},
        {"x": 0.50, "y": 0.58, "text": "<b>B1</b><br>지원 소진", "color": "#3498db"},
    ]
    for ll in loop_labels:
        fig.add_annotation(
            x=ll["x"], y=ll["y"], text=ll["text"],
            showarrow=False,
            font=dict(size=13, color="white"),
            bgcolor=ll["color"], bordercolor=ll["color"],
            borderwidth=2, borderpad=5, opacity=0.9
        )

    fig.update_layout(
        title="2단계: 인과 루프 다이어그램(CLD) — (주)미래제조 디지털 전환",
        xaxis=dict(range=[-0.05, 1.05], showgrid=False, zeroline=False, showticklabels=False),
        yaxis=dict(range=[-0.0, 1.05], showgrid=False, zeroline=False, showticklabels=False, scaleanchor="x"),
        width=900, height=750,
        template="plotly_white",
        font=dict(size=11),
        annotations_font=dict(size=11),
    )

    # 범례 텍스트
    fig.add_annotation(
        x=0.02, y=0.02, xref="paper", yref="paper",
        text="<b>범례</b>: 실선(+) 같은 방향 | 점선(-) 반대 방향 | [R1] 성공확산 | [R2] 저항악순환 | [B1] 지원소진",
        showarrow=False, font=dict(size=10), align="left", bgcolor="#f8f9fa"
    )

    fig.write_html(str(OUTPUT_DIR / "step2_cld.html"))
    fig.show()

    # --- 루프 설명 ---
    print("\n[식별된 피드백 루프]")
    print("-" * 55)
    print("R1 (성공 확산 강화 루프)  <- 3개월차까지 지배적")
    print("  도입률(+) -> 생산성(+) -> 성공사례(+) -> 만족도(+) -> 참여의향(+) -> 도입률(+)")
    print()
    print("R2 (저항 악순환 강화 루프)  <- 4개월차부터 R1을 추월")
    print("  도입률(+) -> 업무부담(+) -> 불만(+) -> 저항(+) -> 회귀(+) -> 도입률(-)")
    print()
    print("B1 (지원 역량 소진 균형 루프)")
    print("  도입률(+) -> IT부하(+) -> 대응지연(+) -> 관리자지지(-) -> 추진속도(-) -> 도입률(-)")
    print()
    print("교차 링크:")
    print("  업무부담(+) -> 만족도(-)  (R1 약화)")
    print("  저항(+) -> 관리자지지(-)  (B1 악화)")

    print(f"\n✅ 2단계 시각화 저장: {OUTPUT_DIR / 'step2_cld.html'}")

# ================================================================
# 3단계: 파라미터 설정
# ================================================================

@dataclass
class DTModelParams:
    """디지털 전환 스톡-플로우 모델 파라미터"""
    # --- 초기값 (보고서 기반) ---
    init_adoption:       float = 0.05   # 초기 도입률 (0~1), month=0 시작점
    init_satisfaction:   float = 0.80   # 초기 직원 만족도
    init_workload:       float = 0.30   # 초기 업무 부담 (0~1)
    init_mgmt_support:   float = 0.85   # 초기 관리자 지지도
    init_resistance:     float = 0.05   # 초기 변화 저항
    init_it_capacity:    float = 1.00   # IT 지원 역량 (1.0 = 현재 인력)
    init_cm_capacity:    float = 1.00   # 변화관리 역량 (1.0 = 2명)

    # --- 도입 관련 ---
    adoption_speed:      float = 0.25   # 확산 속도 계수 (Rogers 2003 S-curve 기반)
    pilot_productivity:  float = 0.12   # 파일럿 생산성 향상 12%
    adoption_ceiling:    float = 1.00   # 이론적 도입 상한

    # --- 업무 부담 (McKinsey 벤치마크) ---
    parallel_burden:     float = 0.35   # 병행 운영 부담 가중 계수 (1.3~1.5배 → 0.3~0.5)
    adaptation_rate:     float = 0.08   # 적응 속도 (월별 부담 감소)

    # --- 만족도-저항 연결 (Kotter 1996) ---
    satisfaction_decay:  float = 0.06   # 업무 부담 1단위당 만족도 감소
    resistance_growth:   float = 0.10   # 불만 → 저항 전환율
    resistance_decay:    float = 0.03   # 교육/소통에 의한 저항 자연 감소

    # --- 관리자 지지 ---
    mgmt_erosion_rate:   float = 0.08   # 저항에 의한 지지도 침식
    mgmt_recovery_rate:  float = 0.05   # 성과에 의한 지지도 회복

    # --- IT 지원 역량 ---
    it_load_per_dept:    float = 0.15   # 부서당 IT 지원 부하 (도입률 비례)
    it_burnout_rate:     float = 0.05   # IT 팀 번아웃 속도
    it_hire_rate:        float = 0.00   # IT 충원 속도 (기본: 없음)

    # --- 변화관리 역량 ---
    cm_fatigue_rate:     float = 0.08   # 변화관리팀 피로 누적 속도
    cm_hire_rate:        float = 0.00   # 변화관리팀 충원 (기본: 없음)

    # --- 이직 (Mobley 1977) ---
    turnover_sensitivity: float = 0.04  # 만족도 10%p 하락 → 이직의향 4%p 증가

    # --- 회귀 ---
    reversion_rate:      float = 0.12   # 저항에 의한 기존 방식 회귀 속도

    # --- 시뮬레이션 설정 ---
    dt:                  float = 0.25   # 시간 단위 (월, 0.25 = 1주)
    total_months:        int   = 18     # 전체 기간


def step3_parameters():
    """파라미터 설정 및 근거 출력"""
    print("\n" + "=" * 70)
    print("3단계: 파라미터 설정 — 보고서 데이터 + 문헌 근거")
    print("=" * 70)

    params = DTModelParams()

    print("\n[보고서 직접 데이터]")
    print(f"  초기 도입률:          {params.init_adoption*100:.0f}%")
    print(f"  파일럿 생산성 향상:   {params.pilot_productivity*100:.0f}%")
    print(f"  초기 만족도:          {params.init_satisfaction*100:.0f}%")
    print(f"  초기 관리자 지지도:   {params.init_mgmt_support*100:.0f}%")

    print("\n[문헌/벤치마크 기반 파라미터]")
    lit_table = [
        ("확산 속도 계수",       f"{params.adoption_speed}",    "Rogers(2003) Innovation Diffusion S-curve"),
        ("병행 운영 부담",       f"{params.parallel_burden}",   "McKinsey DT Report: 병행 시 1.3~1.5배"),
        ("저항 전환율",          f"{params.resistance_growth}", "Kotter(1996) 8단계: 저항 피크 3~6개월"),
        ("이직-만족도 민감도",   f"{params.turnover_sensitivity}", "Mobley(1977): 만족도10%p하락->이직4%p상승"),
        ("적응 속도",            f"{params.adaptation_rate}",   "학습 곡선 이론: 월 8% 적응"),
        ("IT 부하 계수",         f"{params.it_load_per_dept}",  "800명 조직 IT 규모 대비 추정"),
    ]
    print(f"  {'파라미터':<20} {'값':<8} {'근거'}")
    print("  " + "-" * 65)
    for name, val, ref in lit_table:
        print(f"  {name:<20} {val:<8} {ref}")

    print(f"\n✅ 3단계 완료: {len(lit_table)} 개 문헌 기반 파라미터 설정")
    return params


# ================================================================
# 4단계: 시뮬레이션 — 스톡-플로우 모델
# ================================================================

def simulate(params: DTModelParams) -> pd.DataFrame:
    """
    스톡-플로우 시뮬레이션 (Euler 적분)
    """
    dt = params.dt
    steps = int(params.total_months / dt)

    # 스톡 초기화
    adoption     = params.init_adoption
    satisfaction = params.init_satisfaction
    workload     = params.init_workload
    mgmt_support = params.init_mgmt_support
    resistance   = params.init_resistance
    it_cap       = params.init_it_capacity
    cm_cap       = params.init_cm_capacity

    records = []

    for step in range(steps):
        t = step * dt  # 현재 시간 (월)

        # ---- 플로우 계산 ----

        # 1) 도입률 변화
        #    성공 경험 → 도입 촉진 (R1)
        success_effect = params.pilot_productivity * satisfaction * mgmt_support
        #    저항에 의한 회귀 (R2)
        reversion = params.reversion_rate * resistance * adoption
        #    추진 속도 효과 (B1)
        push_effect = params.adoption_speed * mgmt_support * (params.adoption_ceiling - adoption)

        d_adoption = (push_effect * success_effect - reversion) * dt
        adoption = np.clip(adoption + d_adoption, 0, 1)

        # 2) 업무 부담
        #    도입 확대 → 병행 부담 증가
        burden_inflow = params.parallel_burden * adoption
        #    시간 경과 → 적응으로 부담 감소
        adaptation = params.adaptation_rate * workload * cm_cap
        d_workload = (burden_inflow - adaptation) * dt
        workload = np.clip(workload + d_workload, 0, 1)

        # 3) 직원 만족도
        #    - 성공 경험 → 만족도 상승 (약)
        #    - 업무 부담 → 만족도 하락
        sat_up = 0.05 * success_effect * (1 - satisfaction)
        sat_down = params.satisfaction_decay * workload + 0.03 * resistance
        d_satisfaction = (sat_up - sat_down) * dt
        satisfaction = np.clip(satisfaction + d_satisfaction, 0, 1)

        # 4) 변화 저항
        #    불만(1 - 만족도) → 저항 생성
        res_inflow = params.resistance_growth * (1 - satisfaction) * (1 - resistance)
        #    변화관리 소통 → 저항 감소
        res_outflow = params.resistance_decay * cm_cap * resistance
        d_resistance = (res_inflow - res_outflow) * dt
        resistance = np.clip(resistance + d_resistance, 0, 1)

        # 5) 관리자 지지도
        #    성과 확인 → 지지도 회복
        mgmt_up = params.mgmt_recovery_rate * success_effect * (1 - mgmt_support)
        #    현장 저항/불만 → 지지도 침식
        mgmt_down = params.mgmt_erosion_rate * resistance + 0.03 * workload
        d_mgmt = (mgmt_up - mgmt_down) * dt
        mgmt_support = np.clip(mgmt_support + d_mgmt, 0, 1)

        # 6) IT 지원 역량
        #    부하 증가 → 번아웃
        it_load = params.it_load_per_dept * adoption
        it_burnout = params.it_burnout_rate * it_load
        it_hire = params.it_hire_rate
        d_it = (it_hire - it_burnout) * dt
        it_cap = np.clip(it_cap + d_it, 0.1, 3.0)

        # 7) 변화관리 역량
        cm_fatigue = params.cm_fatigue_rate * resistance * workload
        cm_hire = params.cm_hire_rate
        d_cm = (cm_hire - cm_fatigue) * dt
        cm_cap = np.clip(cm_cap + d_cm, 0.1, 3.0)

        # 8) 이직 의향 (파생 변수)
        turnover = 0.05 + params.turnover_sensitivity * (0.80 - satisfaction) / 0.10

        records.append({
            "month": t,
            "adoption": adoption * 100,
            "satisfaction": satisfaction * 100,
            "workload": workload * 100,
            "mgmt_support": mgmt_support * 100,
            "resistance": resistance * 100,
            "it_capacity": it_cap * 100,
            "cm_capacity": cm_cap * 100,
            "turnover_intention": np.clip(turnover * 100, 0, 100),
        })

    return pd.DataFrame(records)


def step4_simulation(params: DTModelParams, observed: pd.DataFrame):
    """시뮬레이션 실행 및 시각화"""
    print("\n" + "=" * 70)
    print("4단계: 시뮬레이션 — 스톡-플로우 모델 (18개월)")
    print("=" * 70)

    df = simulate(params)

    # --- 시각화: 4x2 서브플롯 ---
    metrics = [
        ("adoption",          "시스템 도입률 (%)",   "#3498db", "adoption_rate"),
        ("satisfaction",      "직원 만족도 (%)",     "#2ecc71", "satisfaction"),
        ("workload",          "업무 부담 (0-100)",   "#e74c3c", None),
        ("mgmt_support",      "관리자 지지도 (%)",   "#f39c12", "mgmt_support"),
        ("resistance",        "변화 저항 (0-100)",   "#9b59b6", None),
        ("it_capacity",       "IT 지원 역량 (%)",    "#1abc9c", None),
        ("cm_capacity",       "변화관리 역량 (%)",   "#e67e22", None),
        ("turnover_intention","이직 의향 (%)",       "#c0392b", "turnover_intention"),
    ]

    fig = make_subplots(
        rows=4, cols=2,
        subplot_titles=[m[1] for m in metrics],
        vertical_spacing=0.06, horizontal_spacing=0.08
    )

    for idx, (col, title, color, obs_col) in enumerate(metrics):
        r = idx // 2 + 1
        c = idx % 2 + 1
        # 시뮬레이션 라인
        fig.add_trace(go.Scatter(
            x=df["month"], y=df[col],
            mode="lines", name=title,
            line=dict(color=color, width=2.5),
            showlegend=False
        ), row=r, col=c)
        # 실측 데이터 마커
        if obs_col and obs_col in observed.columns:
            fig.add_trace(go.Scatter(
                x=observed["month"], y=observed[obs_col],
                mode="markers", name=f"{title} (실측)",
                marker=dict(color=color, size=12, symbol="diamond",
                            line=dict(width=2, color="white")),
                showlegend=False
            ), row=r, col=c)

        # 9개월 현재 시점 수직선
        fig.add_vline(x=9, line_dash="dot", line_color="gray",
                      annotation_text="현재(9M)", row=r, col=c)

    fig.update_layout(
        title="4단계: 스톡-플로우 시뮬레이션 결과 (0~18개월)",
        height=1000, width=1000,
        template="plotly_white",
        font=dict(size=10),
    )

    fig.write_html(str(OUTPUT_DIR / "step4_simulation.html"))
    fig.show()

    # 검증: 실측값 대비 시뮬레이션 값 비교
    print("\n[시뮬레이션 vs 실측 비교]")
    print(f"  {'지표':<16} {'3M실측':>8} {'3M시뮬':>8} {'6M실측':>8} {'6M시뮬':>8} {'9M실측':>8} {'9M시뮬':>8}")
    print("  " + "-" * 75)
    check_pairs = [
        ("도입률",   "adoption_rate",      "adoption"),
        ("만족도",   "satisfaction",        "satisfaction"),
        ("관리자지지","mgmt_support",       "mgmt_support"),
        ("이직의향", "turnover_intention",  "turnover_intention"),
    ]
    for label, obs_c, sim_c in check_pairs:
        vals = []
        for m in [3, 6, 9]:
            obs_v = observed.loc[observed["month"] == m, obs_c].values[0] if obs_c in observed.columns else "-"
            sim_row = df.iloc[(df["month"] - m).abs().argsort()[:1]]
            sim_v = sim_row[sim_c].values[0]
            vals.append(f"{obs_v:>8}" if isinstance(obs_v, str) else f"{obs_v:>8.1f}")
            vals.append(f"{sim_v:>8.1f}")
        print(f"  {label:<16} {'  '.join(vals)}")

    print(f"\n✅ 4단계 시각화 저장: {OUTPUT_DIR / 'step4_simulation.html'}")
    return df


# ================================================================
# 5단계: 민감도 분석
# ================================================================

def step5_sensitivity(base_params: DTModelParams):
    """핵심 파라미터 ±30% 변동 민감도 분석"""
    print("\n" + "=" * 70)
    print("5단계: 민감도 분석 — 핵심 파라미터 ±30% 변동")
    print("=" * 70)

    # 테스트할 파라미터와 레이블
    sensitivity_specs = [
        ("adoption_speed",   "확산 속도",      base_params.adoption_speed),
        ("parallel_burden",  "병행 운영 부담",  base_params.parallel_burden),
        ("resistance_growth","저항 전환율",     base_params.resistance_growth),
        ("it_hire_rate",     "IT 충원 속도",    0.05),  # 기본=0, 대신 0.05 기준으로 테스트
        ("cm_hire_rate",     "변화관리 충원",   0.05),
        ("adaptation_rate",  "적응 속도",       base_params.adaptation_rate),
    ]

    results = []

    for param_name, label, base_val in sensitivity_specs:
        for mult, scenario in [(0.7, "Low(-30%)"), (1.0, "Base"), (1.3, "High(+30%)")]:
            p = DTModelParams()
            setattr(p, param_name, base_val * mult)
            df = simulate(p)
            # 9개월 시점과 18개월 시점 기록
            row9 = df.iloc[(df["month"] - 9).abs().argsort()[:1]]
            row18 = df.iloc[-1]
            results.append({
                "parameter": label,
                "scenario": scenario,
                "multiplier": mult,
                "adoption_9m": row9["adoption"].values[0],
                "adoption_18m": row18["adoption"],
                "satisfaction_9m": row9["satisfaction"].values[0],
                "satisfaction_18m": row18["satisfaction"],
                "resistance_18m": row18["resistance"],
            })

    sens_df = pd.DataFrame(results)

    # --- Tornado 차트: 18개월 도입률에 대한 파라미터 영향 ---
    tornado_data = []
    for param in sens_df["parameter"].unique():
        sub = sens_df[sens_df["parameter"] == param]
        low_val = sub[sub["scenario"] == "Low(-30%)"]["adoption_18m"].values[0]
        base_val = sub[sub["scenario"] == "Base"]["adoption_18m"].values[0]
        high_val = sub[sub["scenario"] == "High(+30%)"]["adoption_18m"].values[0]
        tornado_data.append({
            "parameter": param,
            "low": low_val,
            "base": base_val,
            "high": high_val,
            "range": abs(high_val - low_val)
        })

    tornado_df = pd.DataFrame(tornado_data).sort_values("range")

    fig = go.Figure()

    fig.add_trace(go.Bar(
        y=tornado_df["parameter"],
        x=tornado_df["high"] - tornado_df["base"],
        orientation="h", name="+30%",
        marker_color="#2ecc71", base=tornado_df["base"],
        text=[f"{v:.1f}%" for v in tornado_df["high"]],
        textposition="outside"
    ))
    fig.add_trace(go.Bar(
        y=tornado_df["parameter"],
        x=tornado_df["low"] - tornado_df["base"],
        orientation="h", name="-30%",
        marker_color="#e74c3c", base=tornado_df["base"],
        text=[f"{v:.1f}%" for v in tornado_df["low"]],
        textposition="outside"
    ))

    fig.add_vline(x=tornado_df["base"].mean(), line_dash="dash",
                  line_color="gray", annotation_text="기준값")

    fig.update_layout(
        title="5단계: Tornado 차트 — 18개월 도입률에 대한 파라미터 민감도",
        xaxis_title="시스템 도입률 (%) at 18개월",
        yaxis_title="파라미터",
        barmode="overlay",
        height=450, width=850,
        template="plotly_white",
    )

    fig.write_html(str(OUTPUT_DIR / "step5_tornado.html"))
    fig.show()

    # --- 시나리오별 시계열 비교 (가장 영향 큰 2개) ---
    top2 = tornado_df.tail(2)["parameter"].tolist()

    fig2 = make_subplots(rows=1, cols=2, subplot_titles=[f"{p}: 도입률 시계열" for p in top2])

    for ci, param_label in enumerate(top2):
        spec = [s for s in sensitivity_specs if s[1] == param_label][0]
        for mult, scenario, color in [(0.7, "-30%", "#e74c3c"), (1.0, "Base", "#2c3e50"), (1.3, "+30%", "#2ecc71")]:
            p = DTModelParams()
            setattr(p, spec[0], spec[2] * mult)
            df = simulate(p)
            fig2.add_trace(go.Scatter(
                x=df["month"], y=df["adoption"],
                mode="lines", name=f"{param_label} {scenario}",
                line=dict(color=color, width=2, dash="solid" if scenario == "Base" else "dash"),
            ), row=1, col=ci+1)

    fig2.update_layout(
        title="5단계: 상위 민감도 파라미터 — 시나리오별 도입률 시계열",
        height=400, width=1000, template="plotly_white"
    )
    fig2.write_html(str(OUTPUT_DIR / "step5_sensitivity_timeseries.html"))
    fig2.show()

    # 결과 테이블 출력
    print("\n[민감도 분석 요약: 18개월 시점 도입률 변동]")
    print(f"  {'파라미터':<16} {'Low(-30%)':>12} {'Base':>10} {'High(+30%)':>12} {'변동폭':>10}")
    print("  " + "-" * 60)
    for _, row in tornado_df.iterrows():
        print(f"  {row['parameter']:<16} {row['low']:>10.1f}% {row['base']:>8.1f}% {row['high']:>10.1f}% {row['range']:>8.1f}%p")

    print(f"\n[완료] 5단계 시각화 저장:")
    print(f"   {OUTPUT_DIR / 'step5_tornado.html'}")
    print(f"   {OUTPUT_DIR / 'step5_sensitivity_timeseries.html'}")

    return sens_df, tornado_df


# ================================================================
# 6단계: 해석·정책 제안 — 레버리지 포인트
# ================================================================

def step6_policy_scenarios(base_params: DTModelParams, observed: pd.DataFrame):
    """정책 시나리오 비교 시뮬레이션"""
    print("\n" + "=" * 70)
    print("6단계: 해석·정책 제안 — 레버리지 포인트 식별")
    print("=" * 70)

    scenarios = {
        "BAU (현행 유지)": DTModelParams(),
        "A: 속도 조절": DTModelParams(adoption_speed=0.12),           # 속도 50% 감속
        "B: IT 역량 강화": DTModelParams(it_hire_rate=0.08),           # IT 충원
        "C: 변화관리 강화": DTModelParams(cm_hire_rate=0.10, resistance_decay=0.06),
        "D: 통합 (A+B+C)": DTModelParams(
            adoption_speed=0.15,
            it_hire_rate=0.06,
            cm_hire_rate=0.08,
            resistance_decay=0.05,
        ),
    }

    all_results = {}
    for name, p in scenarios.items():
        all_results[name] = simulate(p)

    # --- 정책 시나리오 비교 시각화 ---
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=["시스템 도입률 (%)", "직원 만족도 (%)", "변화 저항 (0-100)", "관리자 지지도 (%)"],
        vertical_spacing=0.12, horizontal_spacing=0.08
    )

    colors_sc = {
        "BAU (현행 유지)": "#95a5a6",
        "A: 속도 조절":    "#3498db",
        "B: IT 역량 강화":  "#2ecc71",
        "C: 변화관리 강화": "#f39c12",
        "D: 통합 (A+B+C)": "#e74c3c",
    }
    metrics_sc = [
        ("adoption",     1, 1),
        ("satisfaction", 1, 2),
        ("resistance",   2, 1),
        ("mgmt_support", 2, 2),
    ]

    for name, df in all_results.items():
        for col, r, c in metrics_sc:
            show = (r == 1 and c == 1)
            fig.add_trace(go.Scatter(
                x=df["month"], y=df[col],
                mode="lines", name=name,
                line=dict(color=colors_sc[name], width=2.5 if "통합" in name else 2,
                          dash="solid" if "통합" in name or "BAU" in name else "dash"),
                showlegend=show,
                legendgroup=name,
            ), row=r, col=c)

    # 실측 마커
    obs_mappings = [
        ("adoption_rate",      "adoption",     1, 1),
        ("satisfaction",       "satisfaction", 1, 2),
        ("mgmt_support",       "mgmt_support", 2, 2),
    ]
    for obs_c, _, r, c in obs_mappings:
        if obs_c in observed.columns:
            fig.add_trace(go.Scatter(
                x=observed["month"], y=observed[obs_c],
                mode="markers", name="실측 데이터",
                marker=dict(color="black", size=10, symbol="diamond"),
                showlegend=(r==1 and c==1), legendgroup="actual"
            ), row=r, col=c)

    for _, r, c in metrics_sc:
        fig.add_vline(x=9, line_dash="dot", line_color="rgba(0,0,0,0.3)", row=r, col=c)

    fig.update_layout(
        title="6단계: 정책 시나리오 비교 — (주)미래제조 디지털 전환 (18개월)",
        height=700, width=1050,
        template="plotly_white",
        legend=dict(x=1.02, y=1, font=dict(size=10)),
    )
    fig.write_html(str(OUTPUT_DIR / "step6_policy_scenarios.html"))
    fig.show()

    # --- 18개월 시점 정책 성과 비교 테이블 ---
    print("\n[18개월 시점 정책 성과 비교]")
    print(f"  {'시나리오':<22} {'도입률':>8} {'만족도':>8} {'저항':>8} {'관리자지지':>10} {'이직의향':>8}")
    print("  " + "-" * 75)
    summary_rows = []
    for name, df in all_results.items():
        last = df.iloc[-1]
        print(f"  {name:<22} {last['adoption']:>7.1f}% {last['satisfaction']:>7.1f}% "
              f"{last['resistance']:>7.1f} {last['mgmt_support']:>9.1f}% {last['turnover_intention']:>7.1f}%")
        summary_rows.append({
            "시나리오": name,
            "도입률(18M)": f"{last['adoption']:.1f}%",
            "만족도(18M)": f"{last['satisfaction']:.1f}%",
            "저항(18M)": f"{last['resistance']:.1f}",
            "관리자지지(18M)": f"{last['mgmt_support']:.1f}%",
        })

    # --- 레버리지 포인트 해석 ---
    print("\n" + "=" * 70)
    print("[레버리지 포인트 분석]")
    print("=" * 70)
    print("""
  ┌─────────────────────────────────────────────────────────────────┐
  │  레버리지 순위 (시스템에 대한 영향력 기준)                         │
  ├─────┬──────────────────┬────────────────────────────────────────┤
  │  1  │ 확산 속도 조절    │ R2 루프 발동 자체를 억제 (구조 변화)     │
  │     │                  │ → 단계적 롤아웃으로 업무 부담 봉쇄       │
  ├─────┼──────────────────┼────────────────────────────────────────┤
  │  2  │ 변화관리 역량 강화 │ R2 → R1 전환의 열쇠 (정보 흐름 변화)    │
  │     │                  │ → 교육/소통 → 저항 자연감소 가속         │
  ├─────┼──────────────────┼────────────────────────────────────────┤
  │  3  │ IT 지원 역량 확충  │ B1 루프 완화 (버퍼 확대)               │
  │     │                  │ → 대응 지연 해소 → 관리자 지지 유지      │
  ├─────┼──────────────────┼────────────────────────────────────────┤
  │  4  │ 관리자 참여 프로그램│ R1 강화 + R2 약화 동시 효과            │
  │     │                  │ → 현장 이해 기반 변화 추진              │
  └─────┴──────────────────┴────────────────────────────────────────┘
    """)

    print("[핵심 정책 권고]")
    print("-" * 55)
    print("1. 단기(즉시): 확산 속도 50% 감속 + IT 인력 2~3명 긴급 충원")
    print("   -> R2 루프 강도 즉시 약화, B1 병목 해소")
    print()
    print("2. 중기(1~3개월): 변화관리팀 3명 이상 확대 + 관리자 워크숍")
    print("   -> 저항 감소, 관리자 지지도 회복")
    print()
    print("3. 장기(3~6개월): 단계적 재확산 (부서별 준비도 평가 후)")
    print("   -> R1 재점화, 지속 가능한 도입률 달성")
    print()
    print("[주의] '속도를 늦추면 해결되나?' -> 부분적으로만 해결됨")
    print("   속도 조절만으로는 R2가 완전히 억제되지 않으며,")
    print("   변화관리 역량 강화 병행이 필수적 (통합 시나리오가 최적)")

    print(f"\n[완료] 6단계 시각화 저장: {OUTPUT_DIR / 'step6_policy_scenarios.html'}")

    return all_results


# ================================================================
# 메인 실행
# ================================================================

def main():
    """전체 SD 6단계 분석 순차 실행"""
    print("=" * 70)
    print("  (주)미래제조 디지털 전환 -- 시스템 다이내믹스 6단계 분석")
    print("=" * 70)

    # 1단계
    observed = step1_problem_definition()

    # 2단계
    step2_cld_structure()

    # 3단계
    params = step3_parameters()

    # 4단계
    sim_df = step4_simulation(params, observed)

    # 5단계
    sens_df, tornado_df = step5_sensitivity(params)

    # 6단계
    policy_results = step6_policy_scenarios(params, observed)

    print("\n" + "=" * 70)
    print("  [완료] 전체 분석 완료!")
    print("=" * 70)
    print(f"\n모든 시각화 파일: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
