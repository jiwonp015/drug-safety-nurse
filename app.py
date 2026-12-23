import streamlit as st
from PIL import Image
import google.generativeai as genai

# --- AI 설정 ---
GOOGLE_API_KEY = "AIzaSyDLxJRi6BRKoLVDShZVSMlb4o2ypYZVBq4" 
genai.configure(api_key=GOOGLE_API_KEY)
model = genai.GenerativeModel('gemini-2.5-flash')

# 약물 데이터베이스
drug_db = {
    "타이레놀": {"성분": "아세트아미노펜", "효과": "해열 및 진통", "금기병력": "간질환", "부작용": "간 수치 상승", "병용금기": "술(알코올)"},
    "부루펜": {"성분": "이부프로펜", "효과": "소염 및 진통", "금기병력": "위궤양", "부작용": "위장 출혈", "병용금기": "아스피린"},
    "아스피린": {"성분": "아스피린", "효과": "혈전 예방", "금기병력": "천식", "부작용": "위장 장애", "병용금기": "부루펜"},
    "슈다페드정": {"성분": "슈도에페드린", "효과": "코막힘 완화", "금기병력": "고혈압", "부작용": "혈압 상승, 불면", "병용금기": "교감신경흥분제"}
}

st.set_page_config(page_title="스마트 약물 안전 분석기", page_icon="💊")

# --- 사이드바: 환자 건강 정보 ---
st.sidebar.header("👤 환자 건강 프로필")
user_history = st.sidebar.multiselect("보유 질환 선택:", ["간질환", "위궤양", "천식", "고혈압", "당뇨", "녹내장"])
other_history = st.sidebar.text_input("목록에 없는 기타 병력 직접 입력:")
if other_history:
    user_history.append(other_history)

st.title("💊 통합 약물 안전 분석 서비스")

# --- [기능 1] 사진 업로드 및 AI 자동 분석 ---
st.markdown("### 📸 1단계: 약 사진 또는 처방전 업로드 (AI 자동 분석)")
uploaded_file = st.file_uploader("사진을 올려주세요", type=["jpg", "png", "jpeg"])

if uploaded_file:
    img = Image.open(uploaded_file)
    st.image(img, width=300, caption="업로드된 사진")
    
    # ⭕ 사진이 올라오면 AI가 즉시 사진을 분석합니다!
    with st.spinner("AI가 사진 속 약물 정보를 분석하고 있습니다..."):
        try:
            # 이미지와 텍스트 프롬프트를 동시에 AI에게 전달
            image_prompt = (
                f"당신은 전문 간호사입니다. 제공된 약 사진 또는 처방전 이미지를 분석하여 "
                f"어떤 약인지 이름을 알아내고, 환자의 병력({', '.join(user_history)})을 고려했을 때 "
                f"안전하게 복용할 수 있는지, 주의해야 할 부작용은 무엇인지 친절하고 정확하게 설명해 주세요."
            )
            # 이미지와 프롬프트를 리스트로 묶어서 전달합니다.
            response = model.generate_content([img, image_prompt])
            
            st.success("🎯 AI 사진 분석 결과")
            st.write(response.text)
        except Exception as e:
            st.error(f"사진 분석 중 오류가 발생했습니다: {e}")

st.divider()

# --- [기능 2] 약 이름으로 직접 안전 검사 ---
st.markdown("### 🔎 2단계: 약 이름으로 안전 검사 (데이터베이스 검색)")
search_name = st.text_input("약 이름을 직접 입력해서 검사할 수도 있습니다 (예: 타이레놀):")

if search_name:
    if search_name in drug_db:
        data = drug_db[search_name]
        st.success(f"✅ [{search_name}] 분석 결과")
        st.write(f"**💊 성분:** {data['성분']} | **✨ 기대 효과:** {data['효과']}")
        if data['금기병력'] in user_history:
            st.error(f"🚨 위험! 환자의 병력('{data['금기병력']}')과 충돌합니다. 복용 전 전문가와 상담하세요.")
        else:
            st.success("✅ 현재 입력된 병력상으로는 복용이 가능해 보입니다.")
        st.warning(f"**⚠️ 주의 부작용:** {data['부작용']}")
        st.error(f"**🚫 병용 금기:** {data['병용금기']}")
    else:
        st.error("데이터베이스에 없는 약물입니다. 아래 AI 상담 기능을 이용해 보세요.")

st.divider()

# --- [기능 3] 생성형 AI 질문 공간 ---
st.markdown("### 🤖 3단계: AI 간호사에게 질문하기")
user_question = st.text_area("질문을 입력하세요:", placeholder="예: 아스피린을 먹고 있는데 타이레놀을 같이 먹어도 되나요?")

if st.button("AI에게 물어보기"):
    if user_question:
        with st.spinner("AI 답변 준비 중..."):
            try:
                prompt = f"너는 전문 간호사야. 환자의 다음 질문에 친절하고 의학적으로 정확하게 답해줘: {user_question}"
                response = model.generate_content(prompt)
                st.markdown("#### 💬 AI 답변")
                st.write(response.text)
            except Exception as e:
                st.error(f"오류가 발생했습니다: {e}")
    else:
        st.warning("질문을 입력한 뒤 버튼을 눌러주세요.")

st.caption("---")
st.caption("🩺 본 프로그램은 간호 진로 및 코딩 동아리 활동 목적으로 제작되었습니다.")
