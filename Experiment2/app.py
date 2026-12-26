"""Streamlit 界面，使用 run_ui.py 启动。"""
from pathlib import Path
from html import escape
import tempfile
import os
import streamlit as st
from PIL import Image
from library_paths import WORK, BASE, INDEX
from library_ui import inventory, signature, input_dir, write_lock, batch

st.set_page_config(page_title="本地 AI 智能文献与图像管理助手", page_icon="📚", layout="wide", initial_sidebar_state="expanded")
st.markdown("<style>" + (BASE / "ui.css").read_text(encoding="utf-8-sig") + "</style>", unsafe_allow_html=True)
state = st.session_state
pages = ["资料概览", "论文检索", "以文搜图", "论文管理", "检索库管理"]
state.setdefault("page", 0)
papers, images, chunks, issues = inventory(signature())


def html(code):
    st.markdown(code, unsafe_allow_html=True)


def jump(i):
    state.page = i


def button(label, i, key):
    st.button(label, on_click=jump, args=(i,), key=key, use_container_width=True,
              type="primary" if state.page == i else "secondary")


def heading(en, title, sub):
    html(f'<div class="over">{en}</div>')
    st.title(title)
    html(f'<div class="muted">{sub}</div>')


with st.sidebar:
    html('''<div class="brand"><svg width="46" height="46" viewBox="0 0 46 46">
    <rect width="46" height="46" rx="14" fill="#5b53c7"/>
    <path d="M8 29L23 37L38 29M8 23L23 31L38 23" stroke="#c5c1ff" stroke-width="2.5" fill="none"/>
    <path d="M7 17L23 9L39 17L23 25Z" fill="white"/><circle cx="35" cy="10" r="4" fill="#76e5c3"/>
    </svg><div>本地 AI 智能文献<br>与图像管理助手</div></div>''')
    for i, label in enumerate(pages):
        button(f"0{i+1}　 {label}", i, f"nav{i}")
    st.divider()
    html('<div class="muted"><span class="dot"></span>本地运行 · CPU</div>')
    counter = st.empty()
    counter.caption(f"已索引 {len(papers)} 份文献 · {len(images)} 张图片")
    st.caption("检索索引保存在本机。导入文件夹后，原文件仍留在原处。")
    with st.expander("查看本机存储路径"):
        st.caption("检索索引")
        st.text(str(INDEX))
        st.caption("论文归档")
        st.text(str(WORK / "data"))
for issue in issues:
    st.warning(issue)


def home():
    html('''<div class="hero">
    <strong>本地 AI 智能文献与图像管理助手</strong><div class="sub">用一句话找论文、查图片，按研究主题整理文献。</div>
    <svg viewBox="0 0 360 190" fill="none">
    <g stroke="#afa9ff" opacity=".5" transform="rotate(-19 183 95)">
    <ellipse cx="183" cy="95" rx="169" ry="63"/><ellipse cx="183" cy="95" rx="133" ry="45"/>
    <circle cx="53" cy="85" r="5" fill="#bfbaff"/></g>
    <g stroke-linejoin="round" stroke-width="2">
    <path d="M95 119L175 77L267 115L185 161Z" fill="#6253bd" stroke="#bcb3ff"/>
    <path d="M95 96L175 54L267 92L185 138Z" fill="#8779df" stroke="#cec9ff"/>
    <path d="M95 73L175 31L267 69L185 115Z" fill="#edeaff" stroke="white"/>
    <path d="M128 73L168 52L177 73L206 59L232 72L186 98Z" fill="#6960c5"/>
    <ellipse cx="184" cy="51" rx="9" ry="5" fill="#ed9d60"/>
    <circle cx="302" cy="57" r="7" fill="#67dfc5"/><circle cx="71" cy="131" r="4" fill="#ffbc87"/>
    <path d="M268 138v18m-9-9h18M94 33v14m-7-7h14" stroke="white"/></g></svg></div>''')
    if not (papers or images):
        with st.container(border=True):
            st.subheader("欢迎使用，先导入第一批资料")
            st.write("选择论文或图片，填入本机文件夹路径。导入完成后，就可以用一句话搜索其中的内容。")
            st.caption("首次运行请先下载模型。论文和图片可以分开导入，之后也可以随时追加。")
            st.button("前往检索库管理　→", key="first_import", type="primary", on_click=jump, args=(4,))
        return
    html(f'''<div class="stats"><div class="stat"><i>PDF</i>论文文件<b>{len(papers):,}</b></div>
    <div class="stat"><i>CLIP</i>图库图片<b>{len(images):,}</b></div>
    <div class="stat"><i>MiniLM</i>论文片段<b>{chunks:,}</b></div></div>''')
    a,b = st.columns([1.1,1], gap="large")
    with a:
        st.subheader("文献一览")
        for path, title in list(papers.items())[:4]:
            html(f'<div class="row">{escape(title)}<small>{escape(Path(path).name)}</small></div>')
        button("进入论文检索　→", 1, "papers")
    with b:
        st.subheader("图库预览")
        files = [p for p in images if Path(p).is_file()]
        if files:
            import base64, mimetypes
            tiles = []
            for path in files[:6]:
                p = Path(path)
                if p.stat().st_size > 2500000 or p.suffix.lower() not in {".jpg",".jpeg",".webp",".png"}:
                    continue
                data = base64.b64encode(p.read_bytes()).decode()
                tiles.append(f'<img style="width:100%;height:126px;object-fit:cover;border-radius:12px" src="data:{mimetypes.guess_type(path)[0]};base64,{data}" alt="{escape(p.name)}">')
            html('<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:10px">' + ''.join(tiles) + '</div>')
        button("进入以文搜图　→", 2, "images")


def search(picture):
    key = "img" if picture else "pdf"
    if picture:
        heading("VISUAL SEARCH", "以文搜图", "输入场景描述，中文查询会先在本机翻译为英文。")
    else:
        heading("PAPER SEARCH", "论文检索", "按语义匹配原文，每份文件保留最相关的一个片段。")
    if not (images if picture else papers):
        st.info("尚未建立对应索引。")
        if st.button("前往检索库管理"):
            state["preferred"] = "图片" if picture else "论文"
            jump(4)
            st.rerun()
        return
    examples = ["铁轨上的火车","一盘食物","a person riding a bicycle"] if picture else ["Transformer的自注意力机制","图像与文本对齐","强化学习中的奖励机制"]
    with st.form(key):
        left,mid,right = st.columns([6,1.5,1.4])
        query = left.text_input("搜索描述" if picture else "研究问题", placeholder=examples[0],key="q"+key)
        count = mid.selectbox("结果数", [3,5,8,10],index=1)
        right.markdown('<div style="height:27px"></div>',unsafe_allow_html=True)
        run = right.form_submit_button("搜索",type="primary",use_container_width=True)
    def choose(text):
        state["q"+key] = text
        state["run"+key] = True
    for col, ex in zip(st.columns(3), examples):
        col.button(ex, key=key+ex, on_click=choose, args=(ex,),use_container_width=True)
    if run or state.pop("run"+key,False):
        state.pop("last"+key,None)
        if not query.strip():
            st.warning("请先输入检索内容。")
            return
        with st.spinner("正在本机检索，首次加载模型可能需要几十秒…"):
            if picture:
                from query_translate import translate_query
                from image_search import search_image
                actual = translate_query(query)
                rows = search_image(actual,count,translated=True)
            else:
                from paper_classifier import model
                from paper_search import search_paper
                actual = query
                rows = search_paper(query,count,model=model)
            state["last"+key] = (query,actual,rows)
    if "last"+key not in state:
        st.caption("点击示例即可直接搜索。余弦相似度用于排序，不代表正确概率。")
        return
    original, actual, rows = state["last"+key]
    st.subheader(f"检索结果 · {len(rows)}")
    st.caption(f"查询：{original}" + (f"　 /　英文译文：{actual}" if original!=actual else ""))
    if picture:
        for n,item in enumerate(rows):
            if n%3==0:
                cols=st.columns(3)
            with cols[n%3], st.container(border=True):
                path=Path(item["path"])
                html(f'<span class="tag">#{n+1}　相似度 {item["score"]:.4f}</span>')
                if path.is_file():
                    with Image.open(path) as img:
                        st.image(img, use_column_width=True)
                    st.caption(path.name)
                    with st.expander("图片路径"):
                        st.code(str(path),language=None)
                else:
                    st.warning("原图已移动，请重建索引。")
    else:
        if st.checkbox("仅显示文件路径"):
            st.code("\n".join(r["path"] for r in rows),language=None)
            return
        for n,item in enumerate(rows,1):
            with st.container(border=True):
                html(f'<span class="tag">#{n}　相似度 {item["score"]:.4f}</span>　 第 {item["page"]} 页')
                st.subheader(item["title"])
                st.write(item["text"])
                path=Path(item["path"])
                st.code(str(path),language=None)
                if path.is_file() and path.suffix.lower()==".pdf":
                    with path.open("rb") as f:
                        st.download_button("下载 PDF",f,file_name=path.name,key=f"pdf{n}")
                else:
                    st.warning("文件已移动，请更新索引。")


def manage():
    heading("COLLECTIONS", "论文管理", "单篇添加会分类并加入搜索。批量整理只复制归档，不改变搜索范围。")
    action = st.radio("操作",["添加单篇论文","批量分类整理"],horizontal=True,label_visibility="collapsed")
    topics=st.text_input("分类主题（英文逗号分隔，留空使用默认六类）",placeholder="CV, NLP, RL, Multimodal, Generative, Embodied").strip() or None
    if action=="添加单篇论文":
        upload=st.file_uploader("上传一篇 PDF，保留你的原文件",type=["pdf"])
        if st.button("分类并加入检索库",type="primary",disabled=upload is None):
            from add_paper import add_paper
            with write_lock, tempfile.TemporaryDirectory() as tmp, st.spinner("正在分类并为新论文建立索引…"):
                path=Path(tmp)/Path(upload.name).name
                path.write_bytes(upload.getvalue())
                result=add_paper(path,topics)
                if result:
                    target,title,category,score,count=result
                    state["notice"]=f"已加入 {title} · {category} · 相似度 {score:.4f} · 新增 {count} 段。保存于 {target}"
                else:
                    st.warning("未完成添加。请检查同名归档、类别名称和 PDF 可读性。")
    elif action=="批量分类整理":
        st.caption("逐篇分类，按主题复制并生成 CSV。需要搜索时，请在「检索库管理」追加导入原文件夹。")
        location=st.text_input("PDF 文件夹绝对路径")
        if st.button("开始分类归档",type="primary"):
            directory=input_dir(location)
            if not any(p.suffix.lower()==".pdf" for p in directory.rglob("*") if p.is_file()):
                raise ValueError("目录中没有 PDF 文件")
            with write_lock, st.spinner("正在分析文献…"):
                log,data=batch(directory,topics)
            st.code(log[-1800:],language=None)
            st.download_button("下载分类表",data,file_name="categories.csv",mime="text/csv")
    refresh_stats()


def library():
    heading("INDEX", "检索库管理", "导入文件夹后可按内容搜索。原文件留在原处，不自动分类。")
    preferred = state.pop("preferred", None)
    if preferred:
        state["kind"] = preferred
    kind = st.radio("选择检索库", ["论文","图片"], horizontal=True, key="kind")
    pdf = kind == "论文"
    mode = st.radio("导入方式", ["追加导入", "替换导入"], horizontal=True, key="mode_"+kind)
    replace = mode == "替换导入"
    if replace:
        st.warning("替换后，只搜索这次选择的文件夹。" + ("逐篇添加的论文仍可搜索。" if pdf else "") + "电脑上的原文件不会删除。")
    else:
        st.info("保留原有搜索范围，只处理新路径。可以反复导入同一个文件夹以补充新文件。")
    suffixes = {".pdf"} if pdf else {".jpg",".jpeg",".png",".webp"}
    st.caption("包含子文件夹 · 支持 " + " / ".join(sorted(suffixes)))
    location = st.text_input(kind+"文件夹绝对路径", key="folder_"+kind)
    if not location.strip():
        return
    directory = input_dir(location)
    from folder_import import plan
    paths = [p for p in directory.rglob("*") if p.is_file() and p.suffix.lower() in suffixes]
    todo, skipped = plan("paper" if pdf else "image",paths,replace)
    st.write(f"扫描到 {len(paths)} 个文件，待处理 {len(todo)} 个，跳过 {skipped} 个。")
    if not todo:
        st.info("没有需要导入的文件，原检索库保持不变。")
        return
    confirmed = not replace or st.checkbox("确认替换之前从文件夹导入的"+kind+"搜索范围",key=f"approve_{kind}_{directory}_{len(paths)}")
    if st.button(mode+kind,type="primary",disabled=not confirmed):
        with write_lock, st.spinner("正在计算向量，请保持页面开启…"):
            if pdf:
                from paper_index import index_papers as process
            else:
                from image_index import index_images as process
            count, skipped, failed = process(directory, replace=replace)
            if count:
                state["notice"]=f"{mode}完成，导入 {count} 个文件，跳过 {skipped} 个。"
            if failed:
                st.warning(f"{failed} 个文件未能读取或提取内容。")
    refresh_stats()


def refresh_stats():
    if "notice" in state:
        state.pop("lastpdf",None)
        state.pop("lastimg",None)
        updated, pics, _, _ = inventory(signature())
        counter.caption(f"已索引 {len(updated)} 份文献 · {len(pics)} 张图片")
        st.success(state.pop("notice"))


if "notice" in state:
    st.success(state.pop("notice"))
try:
    [home,lambda:search(False),lambda:search(True),manage,library][state.page]()
except Exception as error:
    st.error(f"操作未完成：{error}")
    st.caption("请检查本地文件是否存在、模型是否已下载。首次使用请参照 README。")
