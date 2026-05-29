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
    st.caption("TUNED_TEST = PASS 인 SQL을 SPACE_NM(namespace) 기준으로 묶어 XML을 생성합니다.")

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

    st.success(f"총 {len(rows)}건 / {len(grouped)}개 namespace 로드 완료")
    st.markdown("---")

    for ns in sorted(grouped.keys()):
        ns_rows = grouped[ns]
        with st.expander(f"**{ns}** ({len(ns_rows)}개 SQL)", expanded=True):
            xml_text = _build_xml(ns, ns_rows)
            st.code(xml_text, language="xml")
