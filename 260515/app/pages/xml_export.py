import streamlit as st
from collections import defaultdict
from utils.db import get_tuned_pass_sqls

_XML_HEADER = (
    '<?xml version="1.0" encoding="UTF-8"?>\n'
    '<!DOCTYPE mapper PUBLIC "-//mybatis.org//DTD Mapper 3.0//EN"'
    ' "http://mybatis.org/dtd/mybatis-3-mapper.dtd">'
)


def _build_xml(namespace: str, rows: list[dict]) -> str:
    lines = [_XML_HEADER, "", f'<mapper namespace="{namespace}">']
    for r in rows:
        tag  = r.get("TAG_KIND", "select").strip() or "select"
        sid  = r.get("SQL_ID", "").strip()
        sql  = r.get("TUNED_SQL", "").strip()
        if tag.lower() in ("select",):
            open_tag = f'  <{tag} id="{sid}" resultType="hashmap">'
        else:
            open_tag = f'  <{tag} id="{sid}">'
        lines.append(open_tag)
        for sql_line in sql.splitlines():
            lines.append(f"    {sql_line}")
        lines.append(f"  </{tag}>")
        lines.append("")
    lines.append("</mapper>")
    return "\n".join(lines)


def render():
    st.title("📄 MyBatis XML Export")
    st.caption("TUNED_TEST = PASS 인 SQL을 namespace 기준으로 선택해 XML을 생성합니다.")

    col_refresh, _ = st.columns([1, 9])
    with col_refresh:
        if st.button("🔄 새로고침"):
            st.rerun()

    try:
        rows = get_tuned_pass_sqls()
    except Exception as e:
        st.error(f"DB 연결 실패: {e}")
        return

    if not rows:
        st.info("TUNED_TEST = PASS 인 SQL이 없습니다.")
        return

    grouped: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        grouped[r.get("SPACE_NM", "(없음)").strip()].append(r)

    namespaces = sorted(grouped.keys())

    col_sel, col_info = st.columns([3, 1])
    with col_sel:
        selected_ns = st.selectbox(
            "Namespace 선택",
            options=namespaces,
            format_func=lambda ns: f"{ns}  ({len(grouped[ns])}개 SQL)",
        )
    with col_info:
        st.metric("전체 namespace", len(namespaces))

    st.markdown("---")

    if selected_ns:
        xml_text = _build_xml(selected_ns, grouped[selected_ns])
        st.code(xml_text, language="xml")
