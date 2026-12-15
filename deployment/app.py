# streamlit demo page for quick testing (the real UI is the html frontend)
import streamlit as st
from inference import DiagnoTechPredictor, DISCLAIMER, DISCLAIMER_AR

st.set_page_config(page_title="DiagnoTech – Chest X-ray AI", page_icon="🩻", layout="wide")


# load model once and keep it in cache
@st.cache_resource
def get_predictor():
    return DiagnoTechPredictor()


st.markdown("<h1 style='color:#0f4c81'>DiagnoTech – Model 2</h1>", unsafe_allow_html=True)
st.caption("Chest X-ray multi-label analysis for 14 findings · EfficientNet-B0+B3 Ensemble · NIH ChestX-ray14")
st.warning(f"{DISCLAIMER}\n\n{DISCLAIMER_AR}")

try:
    predictor = get_predictor()
except Exception as exc:
    st.error(f"Model could not be loaded: {exc}")
    st.stop()

# upload xray image
uploaded = st.file_uploader("Upload a chest X-ray image (PNG / JPG)", type=["png", "jpg", "jpeg"])
if uploaded is None:
    st.info("Upload a frontal chest X-ray to begin.")
    st.stop()

data = uploaded.getvalue()
try:
    with st.spinner("Analysing image..."):
        result = predictor.predict(data)
        image = predictor.load_image(data)
except ValueError as exc:
    st.error(str(exc))
    st.stop()

# show image on left, results on right
col_img, col_res = st.columns([1, 1.3])
with col_img:
    st.subheader("Original X-ray")
    st.image(image, use_container_width=True)
with col_res:
    st.subheader("Results")
    if result["detected_findings"]:
        st.error(result["message_en"])
    else:
        st.success(result["message_en"])
    st.markdown(f"<div dir='rtl' style='text-align:right'>{result['message_ar']}</div>", unsafe_allow_html=True)
    if result["detected_findings"]:
        st.markdown("**Detected findings**")
        for f in result["detected_findings"]:
            with st.expander(f"{f['display_name']}", expanded=True):
                st.write(f["explanation_en"])
                st.markdown(f"<div dir='rtl' style='text-align:right'>{f['explanation_ar']}</div>", unsafe_allow_html=True)
    st.markdown("**Top findings ranked by model signal relative to threshold**")
    for rank, f in enumerate(result["top_findings"], 1):
        flag = "Above threshold" if f["detected"] else "Below threshold"
        st.write(f"{rank}. {f['display_name']} — {flag}")
    st.info(f"{result['guidance_en']}\n\n{result['guidance_ar']}")

st.divider()
# gradcam section
st.subheader("Grad-CAM Explainability")
st.caption("Highlights image regions that most influenced the selected output. It is a visual aid, not clinical proof.")
options = [f["display_name"] for f in (result["detected_findings"] or result["top_findings"])]
choice = st.selectbox("Finding to visualise", options)
idx = predictor.display_names.index(choice)
heat, overlay = predictor.gradcam(image, idx)
c1, c2, c3 = st.columns(3)
c1.image(image.resize((predictor.image_size,) * 2), caption="Original", use_container_width=True)
c2.image(heat, caption=f"Heatmap: {choice}", use_container_width=True)
c3.image(overlay, caption="Overlay", use_container_width=True)
