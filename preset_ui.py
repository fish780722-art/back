import streamlit as st
from streamlit.errors import StreamlitSecretNotFoundError

from presets import PresetStore


def preset_store():
    try:
        dsn = st.secrets.get("presets", {}).get("dsn")
        auth_configured = "auth" in st.secrets
    except StreamlitSecretNotFoundError:
        dsn = None
        auth_configured = False
    if not dsn or not auth_configured:
        st.info("雲端同步尚未設定。")
        return None
    if not st.user.is_logged_in:
        if st.button("使用 Google 登入以同步方案"):
            st.login()
        return None
    if st.button("登出"):
        st.logout()
    subject = st.user.get("sub")
    if not subject:
        st.warning("目前無法確認登入身分。")
        return None
    return PresetStore(dsn, f"google:{subject}")


def render_presets(panel, store, settings, valid):
    with panel:
        try:
            saved = store.list()
        except Exception:
            st.warning("暫時無法讀取雲端方案，請稍後重試。")
            return

        selected = st.selectbox("已儲存方案", list(saved), index=None)
        name = st.text_input("方案名稱", max_chars=80, key="preset_name").strip()
        columns = st.columns(3)
        if columns[0].button("載入", disabled=selected is None):
            values, revision = saved[selected]
            st.session_state["preset_to_apply"] = values
            st.session_state["preset_loaded_revision"] = (selected, revision)
            st.session_state.pop("preset_pending", None)
            st.rerun()

        def expected_revision(target):
            loaded_name, loaded_revision = st.session_state.get("preset_loaded_revision", (None, None))
            if target == loaded_name:
                return loaded_revision
            return saved[target][1]

        try:
            if columns[1].button("儲存", disabled=not name or not valid):
                if name in saved:
                    st.session_state["preset_pending"] = ("save", name, expected_revision(name), settings)
                elif st.session_state.get("preset_loaded_revision", (None, None))[0] == name:
                    st.warning("此方案已在其他裝置刪除，請用新名稱儲存。")
                elif revision := store.save(name, settings):
                    st.session_state["preset_loaded_revision"] = (name, revision)
                    st.session_state["preset_flash"] = f"已儲存「{name}」。"
                    st.rerun()
                else:
                    st.warning("另一台裝置已建立同名方案，請重新載入。")
            if columns[2].button("刪除", disabled=selected is None):
                st.session_state["preset_pending"] = ("delete", selected, expected_revision(selected), None)

            pending = st.session_state.get("preset_pending")
            if pending is not None:
                action, target, revision, snapshot = pending
                label = "覆寫" if action == "save" else "刪除"
                st.warning(f"確認{label}「{target}」？")
                confirm, cancel = st.columns(2)
                if confirm.button(f"確認{label}"):
                    st.session_state.pop("preset_pending", None)
                    changed = (
                        store.save(target, snapshot, revision)
                        if action == "save"
                        else store.delete(target, revision)
                    )
                    if changed:
                        if action == "save":
                            st.session_state["preset_loaded_revision"] = (target, changed)
                        elif st.session_state.get("preset_loaded_revision", (None, None))[0] == target:
                            st.session_state.pop("preset_loaded_revision", None)
                        st.session_state["preset_flash"] = f"已{label}「{target}」。"
                        st.rerun()
                    st.warning("方案已在其他裝置變更，請重新載入後再試。")
                if cancel.button("取消"):
                    st.session_state.pop("preset_pending", None)
                    st.rerun()
        except Exception:
            st.error("雲端操作未能確認，請重新整理方案清單。")

        if message := st.session_state.pop("preset_flash", None):
            st.success(message)
