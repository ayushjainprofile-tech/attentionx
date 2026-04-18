import streamlit as st
import os
import shutil
from core.video_utils import process_video_to_shorts

st.set_page_config(page_title="AttentionX Repurposer", page_icon="⚡", layout="centered")

st.title("⚡ AttentionX AI")
st.subheader("Automated Content Repurposing Engine")

st.markdown("""
Transform your long-form videos into viral vertical clips!
Our AI analyzes audio peaks, tracks faces, and generates dynamic hooks.
""")

uploads_dir = "uploads"
if not os.path.exists(uploads_dir):
    os.makedirs(uploads_dir)

uploaded_file = st.file_uploader("Upload Long-Form Video (16:9)", type=["mp4", "mov", "avi"])

if uploaded_file is not None:
    st.video(uploaded_file)
    
    if st.button("Generate Vertical Clips", type="primary"):
        with st.spinner("Analyzing emotional peaks and processing video... This may take a moment."):
            input_path = os.path.join(uploads_dir, uploaded_file.name)
            with open(input_path, "wb") as f:
                f.write(uploaded_file.getbuffer())
            
            try:
                # Generate Shorts
                clips = process_video_to_shorts(input_path, output_dir="output", window_sec=15)
                
                if clips:
                    st.success(f"Successfully generated {len(clips)} viral clip(s)!")
                    st.balloons()
                    
                    # Display the generated clips
                    cols = st.columns(len(clips) if len(clips) < 3 else 3)
                    for i, clip_path in enumerate(clips):
                        with cols[i % 3]:
                            st.markdown(f"**Clip #{i+1}**")
                            st.video(clip_path)
                            with open(clip_path, "rb") as file:
                                btn = st.download_button(
                                        label=f"Download Clip {i+1}",
                                        data=file,
                                        file_name=os.path.basename(clip_path),
                                        mime="video/mp4"
                                      )
                else:
                    st.warning("No high-energy peaks were detected in the video.")
            except Exception as e:
                st.error(f"An error occurred during processing: {e}")
            finally:
                # Clean up uploaded file
                if os.path.exists(input_path):
                    os.remove(input_path)

st.markdown("---")
st.caption("AttentionX AI Hackathon Project by UnsaidTalks Education")
