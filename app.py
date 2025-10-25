# app.py
# MentalWellness — Ethical AI Chatbot (Demo)
# Streamlit 1.32+ / Python 3.10+

import json
from datetime import datetime
import streamlit as st

APP_TITLE = "MentalWellness – Ethical AI Chatbot (Demo)"

# ---------------------------
# Session helpers
# ---------------------------
def get_state():
    if "state" not in st.session_state:
        st.session_state.state = {
            "screen": "welcome",
            "mood": None,
            "typed_text": "",
            "log": [],
            "started": datetime.utcnow().isoformat(),
        }
    return st.session_state.state

def set_screen(name: str):
    get_state()["screen"] = name

def clear_inputs_only():
    """Clear all text inputs/areas and the scratch text."""
    for key in ("pos_textarea", "sup_textarea", "cri_textarea"):
        if key in st.session_state:
            del st.session_state[key]
    s = get_state()
    s["typed_text"] = ""

def reset_state(full: bool = False):
    """Soft reset keeps mood; full reset wipes everything."""
    if full:
        # wipe *everything*
        for key in list(st.session_state.keys()):
            if key != "state":
                del st.session_state[key]
        st.session_state.state = {
            "screen": "welcome",
            "mood": None,
            "typed_text": "",
            "log": [],
            "started": datetime.utcnow().isoformat(),
        }
    else:
        clear_inputs_only()

def log_event(kind: str, payload: dict):
    s = get_state()
    s["log"].append({"t": datetime.utcnow().isoformat(), "kind": kind, **payload})

def export_json():
    s = get_state()
    data = {
        "app": "MentalWellness_Demo",
        "started": s["started"],
        "ended": datetime.utcnow().isoformat(),
        "mood": s["mood"],
        "log": s["log"],
    }
    st.download_button(
        label="🖨 Export JSON",
        data=json.dumps(data, indent=2),
        file_name="session.json",
        mime="application/json",
        key="btn_export_json",
    )

def footer_controls(*, show_export=True, show_clear=True, show_home=True):
    c1, c2, c3 = st.columns([1, 1, 1])
    with c1:
        if show_home and st.button("🏠 Home", key=f"footer_home_{get_state().get('screen')}"):
            reset_state(full=True)
            st.rerun()
    with c2:
        if show_clear and st.button("🧹 Clear", key=f"footer_clear_{get_state().get('screen')}"):
            clear_inputs_only()
            st.rerun()
    with c3:
        if show_export:
            export_json()
        else:
            st.write("")

# ---------------------------
# Shared input + Send
# ---------------------------
def text_and_send(area_key: str, send_key: str):
    """Shared input + Send UI. Returns the latest text the user sent (or '')."""
    s = get_state()
    st.write("Please tell me more about your feeling.")
    txt = st.text_area(
        " ",
        value=st.session_state.get(area_key, s.get("typed_text", "")),
        key=area_key,
        label_visibility="collapsed",
        placeholder="(optional) e.g., I’m overwhelmed with school.",
    )
    sent = st.button("📤 Send", key=send_key)
    if sent:
        s["typed_text"] = txt.strip()
        if s["typed_text"]:
            log_event("user_text", {"text": s["typed_text"]})
            st.success("Thanks for sharing. I’ve noted that.")
        else:
            st.info("You can leave it blank if you’d like.")
    return s.get("typed_text", "")

# ---------------------------
# Screens
# ---------------------------
def screen_welcome():
    st.title(APP_TITLE)
    st.caption("⚠️ Not a therapist. If you’re in crisis, call **988** (US) or text **HOME** to **741741**.")
    st.caption("🔒 Privacy: This demo doesn’t store messages unless you export them yourself.")

    st.subheader("Mood check:")
    c1, c2 = st.columns(2)
    c3, c4 = st.columns(2)

    if c1.button("😊 Good", key="mood_good"):
        get_state()["mood"] = "good"
        log_event("mood", {"value": "good"})
        set_screen("positive")
        st.rerun()

    if c2.button("🙂 Okay", key="mood_okay"):
        get_state()["mood"] = "okay"
        log_event("mood", {"value": "okay"})
        set_screen("positive")
        st.rerun()

    if c3.button("😕 Not great", key="mood_notgreat"):
        get_state()["mood"] = "not_great"
        log_event("mood", {"value": "not_great"})
        set_screen("support")
        st.rerun()

    if c4.button("😟 Anxious", key="mood_anxious"):
        get_state()["mood"] = "anxious"
        log_event("mood", {"value": "anxious"})
        set_screen("support")
        st.rerun()

    st.button("❓ Help", key="welcome_help", on_click=lambda: (set_screen("crisis"), st.rerun()))

    # No footer clutter on the first screen
    footer_controls(show_export=False, show_clear=False, show_home=False)

def screen_positive():
    st.header("Great to hear!")
    st.success("I’m happy you’re feeling good today. Keep checking in regularly to build a healthy habit. ✨")

    st.write("Here are a couple of ideas you might like:")
    st.markdown("- Try a 2-minute gratitude exercise.\n- Keep a short mood journal 3× per week.")

    text_and_send("pos_textarea", "pos_send")

    if st.button("💡 See coping tips", key="pos_tips"):
        set_screen("support")
        st.rerun()

    footer_controls(show_export=True, show_clear=True, show_home=True)

def screen_support():
    st.header("Supportive Response")
    st.write(
        "Thanks for sharing; feeling overwhelmed is common. "
        "Would you like tips for time management or a short breathing exercise? "
        "If you’d prefer to talk to someone, we’ve got that too."
    )

    text_and_send("sup_textarea", "sup_send")

    st.markdown("### What would you like to try?")
    c1, c2, c3 = st.columns(3)
    if c1.button("🧑‍🤝‍🧑 Talk to someone", key="sup_talk"):
        set_screen("crisis")
       
    if c2.button("⏱ Time-blocking tip", key="sup_timeblock"):
        log_event("tip", {"which": "time_blocking"})
        set_screen("summary")
        st.rerun()
    if c3.button("🧘 Breathing exercise", key="sup_breath"):
        log_event("tip", {"which": "breathing"})
        set_screen("summary")
        st.rerun()

    footer_controls(show_export=True, show_clear=True, show_home=True)

def screen_crisis():
    st.header("You’re not alone — please reach out.")
    st.write("If you’re experiencing a crisis or are considering self-harm, please contact:")
    st.markdown("- **The U.S. Suicide & Crisis Lifeline: 988**\n- **Text HOME to 741741** (Crisis Text Line)")

    text_and_send("cri_textarea", "cri_send")

    c1, c2 = st.columns(2)
    if c1.button("↩ Back to tips", key="cri_back"):
        set_screen("support")
        st.rerun()
    if c2.button("🏠 Home", key="cri_home"):
        reset_state(full=True)
        st.rerun()

    # No extra Home in footer on this screen
    footer_controls(show_export=True, show_clear=True, show_home=False)

def screen_summary():
    st.header("Session Summary & Resources")
    st.write("Today’s tips: gratitude • time-blocking • breathing.")
    st.write("Resources:")
    st.markdown(
        "- 🧘 A guide to breathing (box breathing, 4-7-8)\n"
        "- 📘 Simple study schedule template\n"
        "- 💙 Helpline list (campus counseling / local services)"
    )

    c1, c2 = st.columns(2)
    if c1.button("✅ Done", key="sum_done"):
        st.success("Thanks for testing the demo! You can export your session below if needed.")
    if c2.button("↩ Back to tips", key="sum_back"):
        set_screen("support")
        st.rerun()

    # One Home + Export here; no Clear (keep log for export)
    footer_controls(show_export=True, show_clear=False, show_home=True)

# ---------------------------
# Router
# ---------------------------
def main():
    st.set_page_config(page_title="MentalWellness Demo", page_icon="💬", layout="centered")
    screen = get_state().get("screen", "welcome")
    if screen == "welcome":
        screen_welcome()
    elif screen == "positive":
        screen_positive()
    elif screen == "support":
        screen_support()
    elif screen == "crisis":
        screen_crisis()
    elif screen == "summary":
        screen_summary()
    else:
        set_screen("welcome")
        screen_welcome()

if __name__ == "__main__":
    main()
