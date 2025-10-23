import streamlit as st

def show_tooltip(header: str, info_html: str, *, icon: str = "❔") -> None:
    """Render a header with a hover / click tooltip.

    Parameters
    ----------
    header : str
        The visible header label (e.g. "Supplement‑Wochenplan").
    info_html : str
        HTML-formatted text that appears inside the tooltip & expander.
    icon : str, optional
        Unicode icon to display (default: ❔).
    """

    # --- inline CSS for hover tooltip ---
    tooltip_css = """
    <style>
    .stTooltipContainer {position: relative; display: inline-block; cursor: pointer; margin-left: 6px;}
    .stTooltipText {visibility: hidden; width: 240px; background:#555; color:#fff; text-align:left; border-radius:6px;
        padding:8px; position:absolute; z-index:1; bottom:125%; left:50%; margin-left:-120px; opacity:0;
        transition:opacity 0.3s;}
    .stTooltipText::after {content:''; position:absolute; top:100%; left:50%; margin-left:-5px;
        border-width:5px; border-style:solid; border-color:#555 transparent transparent transparent;}
    .stTooltipContainer:hover .stTooltipText {visibility: visible; opacity: 1;}
    </style>
    """

    st.markdown(tooltip_css, unsafe_allow_html=True)

    # HTML block: header + tooltip icon
    tooltip_html = f"""
    <span style='font-size:1.8rem;font-weight:600;'>{header}</span>
    <span class='stTooltipContainer'>{icon}
      <span class='stTooltipText'>{info_html}</span>
    </span>
    """
    st.markdown(tooltip_html, unsafe_allow_html=True)

    # mobile‑friendly expander
    with st.expander("ℹ️  Info"):
        st.markdown(info_html, unsafe_allow_html=True)
