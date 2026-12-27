// The hosted site contains demo/ only. Keep the original relative links offline.
if (location.protocol === "https:" || location.protocol === "http:") {
  const repository = "https://github.com/jackywjj/jk-smart-diagram/blob/main/";
  document.querySelectorAll('a[href^="../"]').forEach(link => {
    link.href = repository + link.getAttribute("href").slice(3);
  });
}

const find = selector => document.querySelector(selector);
const preview = find(".preview");
const picture = preview.querySelector("img");
const request = find("#request");
const buttons = document.querySelectorAll(".choices button");
const sop = ["原始 SOP", "sop.md"];
const cases = [
  {
    dir: "企业SOP样例/01-客服工单", input: sop,
    kind: find("#kind").textContent, title: find("#title").textContent,
    check: find("#check").textContent, prompt: request.textContent
  },
  {
    dir: "企业SOP样例/02-入职准备", input: sop,
    kind: "岗位操作卡", title: "新员工入职准备",
    check: "缺少 IT 就绪确认时，准备单应保留「待就绪」。收到确认后，回到第 03 步复查。",
    prompt: "用 $jk-smart-diagram 把入职准备手册整理成给行政专员看的竖版操作卡。每步列出动作、通过标准和未通过时的处理，写清何时可以回告 HR。交付 SVG、PNG 和来源索引。"
  },
  {
    dir: "企业SOP样例/03-订单异常", input: sop,
    kind: "异常判断图", title: "订单改址异常处理",
    check: "试走「审批后订单已出库」这条路径。执行前要复查履约状态，发现已出库就转交客服处理。",
    prompt: "用 $jk-smart-diagram 将订单改址 SOP 画成横版异常判断图。按原文顺序列出命中条件、动作和记录要求，标清补齐信息或审批后如何重新判断。交付 SVG、PNG 和来源索引。"
  },
  {
    dir: "首轮样例/01-教程步骤图", input: ["页面快照", "页面快照/functions.html"],
    kind: "教程步骤图", title: "筛出可并行的 Skill",
    check: "对照留档页面核对筛选结果。三个条件同时勾选后剩下 150 项，搜索「采购三单匹配」后只剩 1 项。",
    prompt: "用 $jk-smart-diagram 根据职能地图的页面快照，为新用户制作桌面操作教程。用实际截图标出三个筛选条件、搜索框和第 4 个汇合节点，补充没有结果时的恢复方法。交付 SVG、PNG 和来源索引。"
  },
  {
    dir: "首轮样例/02-课程板书图", input: ["演示脚本", "etag-demo.py"],
    kind: "课程板书图", title: "ETag 对得上，为什么返回 304？",
    check: "让学员先判断第二次响应有没有正文。讲师可在 SVG 中隐藏 teacher-answer 图组，讨论后再公布答案。",
    prompt: "用 $jk-smart-diagram 根据随附的 HTTP 演示和来源说明，给初学者画一张投影板书。依次展示首次获取、条件请求和缓存复用，把随堂题答案放在独立图层。交付 SVG、PNG 和来源索引。"
  },
  {
    dir: "首轮样例/03-结构剖面与工作原理图", input: ["几何基准", "剖面基准.json"],
    kind: "剖面与原理图", title: "桌面丝杆滑台怎样移动？",
    check: "按教学模型的方向约定，正转两圈右移 8 mm。对照俯视图核实两根导向杆都在 A–A 切面外。",
    prompt: "用 $jk-smart-diagram 依据随附的 TRAINING-R1 几何基准画教学用纵剖图。标出切面、部件编号和位移方向，保留独立标注层，注明工程审签待复核。交付 SVG、PNG 和来源索引。"
  }
];

buttons.forEach((button, index) => {
  button.addEventListener("click", () => {
    const item = cases[index];
    buttons.forEach(other => other.setAttribute("aria-pressed", String(other === button)));
    preview.href = item.dir + "/preview.png";
    picture.src = item.dir + "/preview.webp";
    picture.alt = item.title + " · " + item.kind;
    find("#kind").textContent = item.kind;
    find("#title").textContent = item.title;
    find("#check").textContent = item.check;
    request.textContent = item.prompt;
    find("#input").textContent = item.input[0];
    find("#input").href = item.dir + "/" + item.input[1];
    find("#svg").href = item.dir + "/figure.svg";
    find("#evidence").href = item.dir + "/sources.md";
    find("#copy-prompt span").textContent = "复制指令";
  });
});

document.querySelectorAll(".prompt button").forEach(button => {
  const label = button.querySelector("span");
  const text = document.getElementById(button.getAttribute("aria-controls"));
  let resetLabel;
  button.addEventListener("click", async () => {
    clearTimeout(resetLabel);
    try {
      await navigator.clipboard.writeText(text.textContent);
      label.textContent = "已复制";
    } catch {
      const range = document.createRange();
      range.selectNodeContents(text);
      const selection = window.getSelection();
      selection.removeAllRanges();
      selection.addRange(range);
      label.textContent = "已选中，请手动复制";
    }
    resetLabel = setTimeout(() => { label.textContent = "复制指令"; }, 3000);
  });
});

const assetKind = find("#asset-kind");
const position = find("#asset-position");
const assetWidth = find("#asset-width");
const assetFit = find("#asset-fit");

function updateAsset() {
  const kind = assetKind.value;
  const qr = kind === "qr";
  const cover = kind === "photo" && assetFit.selectedIndex === 1;
  const width = assetWidth.value + "%";
  const col = position.selectedIndex % 3;
  const row = Math.floor(position.selectedIndex / 3);
  const edges = [["左边", "", "右边"][col], ["上边", "", "下边"][row]].filter(Boolean);
  const margin = edges.length ? "，距" + edges.join("和") + (edges.length === 2 ? "各" : "") + " 3%" : "";

  find("#asset-size").hidden = qr;
  find("#asset-fit-label").hidden = kind !== "photo";
  find("#asset-size output").textContent = width;
  document.querySelectorAll(".asset-board > *").forEach(el => {
    el.toggleAttribute("hidden", el.id !== "sample-" + kind);
  });
  const sample = find("#sample-" + kind);
  sample.style.width = qr ? "" : width;
  sample.style.aspectRatio = cover ? "4 / 3" : "";
  sample.style.inset = ["3%", "50%", "97%"][row] + " auto auto " + ["3%", "50%", "97%"][col];
  sample.style.transform = 'translate(' + (-50 * col) + '%, ' + (-50 * row) + '%)';

  const file = {logo: "logo.png", photo: "photo.jpg", qr: "qr.png"}[kind];
  const fit = qr ? "保留原尺寸和完整白边，单独留位，交付前提示我扫码核对"
    : cover ? "允许等比裁切铺满 4∶3 的区域，保留中心主体"
    : kind === "logo" ? "保留透明背景，等比完整显示" : "等比完整显示，不裁切";
  const size = qr ? "" : "，宽占画布 " + width;
  find("#asset-request").textContent = "用 $jk-smart-diagram 把我指定的 " + file + " 放在附件底图的" +
    position.value + size + margin + "。" + fit + "。请在本地合成，检查遮挡，交付 PNG 预览。";
  find("#copy-asset span").textContent = "复制指令";
}
[assetKind, position, assetWidth, assetFit].forEach(control => control.addEventListener("input", updateAsset));
updateAsset();

const format = find("#format");
const dg = find("#dg");
function showSheet() {
  const name = dg.value || format.value;
  const style = name.startsWith("DG") ? name : "DG-01";
  const target = format.selectedOptions[0].textContent;
  const title = dg.value ? dg.selectedOptions[0].textContent : target;
  const paper = name.startsWith("A");
  const stem = "多端图解/" + name;
  const picture = find(".multi-image img");
  picture.src = stem + ".webp";
  picture.alt = "工单流程 · " + title;
  find(".multi-image").href = find("#multi-png").href = stem + ".png";
  find("#multi-svg").href = stem + ".svg";
  find("#multi-pdf").hidden = !paper;
  if (paper) find("#multi-pdf").href = stem + ".pdf";
  find("#multi-name").textContent = title;
  find("#multi-info").textContent = "CS-01 / v1.0 · " + (dg.value ? "网页横版" : style);
  const tips = {
    mobile: "四步纵排。手机全宽查看时，沿编号看交接，缺项就回到 01 补齐。",
    social: "两张一组。上篇讲提交与退回，下篇讲处理与关单。切换上、下篇分别下载。",
    wechat: "按正文长度决定图高，逐步往下读，保留退回条件。"
  };
  find("#multi-tip").textContent = tips[name.split("-")[0]] || (paper ?
    "按纸型重新排版，下载 PDF 后按实际大小打印。张贴或分发前请试印。" :
    "横向看四步交接。对照第 02 步，资料齐全进入 03，缺项退回 01。点图放大。");
  const use = name.startsWith("social") ? "小红书 3:4 组图" : target;
  find("#multi-request").textContent = "用 $jk-smart-diagram 把附件 SOP 做成" + use +
    "，采用 " + style + "。标明岗位、分支条件和返回编号，核对条款、字号及文字边界。交付 SVG、PNG、来源索引" +
    (paper ? "和打印 PDF。" : "。");
  find('[aria-controls="multi-request"] span').textContent = "复制指令";
}
format.addEventListener("change", () => { dg.value = ""; showSheet(); });
dg.addEventListener("change", () => { format.value = "web-01"; showSheet(); });
showSheet();

// Static paths also work when the guide is opened directly from disk.
const topics = {
  agent: ["客服助手如何准备答复", "知识库和工单同时检索。订单查询需要授权，答复须由客服复核后发送。",
    "依据附件说明画 AI 工作流。标清并行分支、可选工具的触发条件、结果汇总和人工复核。"],
  architecture: ["预约服务依赖哪些系统", "沿箭头找出两个内部依赖。只有订阅提醒后，服务才会调用外部通知接口。",
    "从附件提取一个核心服务的直接依赖。画出调用方向，区分内部、外部和可选调用。"],
  sequence: ["借书成功前发生了什么", "请求发出后，馆藏服务先返回到期日，借阅台才向读者展示回执。",
    "按附件的成功路径画调用时序图，保留参与方、消息顺序和返回方向。"],
  tree: ["读懂一篇文章的三个问题", "主张、证据、边界是并列的三个阅读角度。试从文章里为每一项找一句原文。",
    "把附件文章整理为一棵知识树，提炼中心概念和并列分支，为各分支标出原文位置。"],
  timeline: ["借阅指南的迭代记录", "日期按时间递增。最后两次事件相隔两周，图上的间距只表示顺序。",
    "用附件中的真实日期画时间轴。每项写清事件和成果，缺少日期时标出待确认项。"],
  funnel: ["从报名到结课", "1,200 人报名，504 人结课，全程转化率为 42%。每一行的比例以上一阶段人数为分母。",
    "按原表顺序绘制同批学员的转化漏斗，核对去重口径，列出各步和全程转化率。"],
  bar: ["哪个渠道带来更多报名", "按首次报名渠道归属。公众号有 460 人，条形从零起算，长度与人数成正比。",
    "把报名汇总表画成分类对比图，保留原顺序、统计窗口和单位，从零起算并标明最高值。"],
  trend: ["每月有多少人完成课程", "五月 480 人，六月 540 人，增加 60 人。以上月为分母，六月环比增长 12.5%。",
    "根据连续自然月汇总表画趋势图。标出原值和末月环比，缺月时先提示我，不要插值。"]
};
const topicTabs = document.querySelectorAll("[data-topic]");
const screenTabs = document.querySelectorAll("[data-screen]");
let activeTopic = topicTabs[0];
let activeSize = screenTabs[matchMedia("(max-width: 650px)").matches ? 1 : 0];
function showTopic() {
  const id = activeTopic.dataset.topic;
  const size = activeSize.dataset.screen;
  const [title, note, prompt] = topics[id];
  const dir = "专题图解/" + id + "/";
  const stem = dir + size + "-01";
  [...topicTabs, ...screenTabs].forEach(el =>
    el.setAttribute("aria-pressed", String(el === activeTopic || el === activeSize)));
  find("#topic-type").textContent = activeTopic.textContent + " · " + activeSize.textContent;
  find("#topic-title").textContent = title;
  find("#topic-key").textContent = note;
  find("#topic-full img").alt = title + " · " + activeSize.textContent;
  find("#topic-full img").src = stem + ".webp";
  find("#topic-full").href = find("#topic-png").href = stem + ".png";
  find("#topic-svg").href = stem + ".svg";
  find("#topic-input").href = dir + "input.md";
  find("#topic-spec").href = dir + "spec.json";
  find("#topic-source").href = dir + "sources.md";
  const data = find("#topic-data");
  data.hidden = !["bar", "trend", "funnel"].includes(id);
  if (!data.hidden) data.href = dir + "data.csv";
  find("#topic-request").textContent = "用 $jk-smart-diagram " + prompt +
    "交付" + activeSize.textContent + " SVG、PNG 和逐项来源索引。";
  find('[aria-controls="topic-request"] span').textContent = "复制指令";
}
topicTabs.forEach(el => el.addEventListener("click", () => { activeTopic = el; showTopic(); }));
screenTabs.forEach(el => el.addEventListener("click", () => { activeSize = el; showTopic(); }));
showTopic();

const kitSheet = find("#kit-sheet");
const kitButtons = document.querySelectorAll("[data-kit]");
const kitNotes = {
  old: "旧版要求在原单记录反馈时间。对照新版，核对新增的留痕字段。",
  academy: "换用云舟学院的主色、署名和页脚。动作、交接条件和版号保持不变。",
  "role-1-1": "第 04 步新增反馈渠道。检查单、培训下篇和手机卡也要同步修改。",
  "role-2-1": "二线核对资料与回传结论的操作没有变化，正文和布局沿用。",
  overview: "第 04 步仍由一线客服负责。标题未变，引用的第 4 条需要复核。",
  lanes: "顺着编号看两次跨岗交接。新版没有改变关单岗位。",
  "branch-1": "资料不全时在原工单写明缺项，退回一线补齐。该分支未变。",
  matrix: "一线执行第 04 步，接收岗按跨岗出口推导。审批人须另查制度。",
  "training-1": "先让学员回答谁核对资料、缺项退到哪里。登记与退回规则沿用。",
  "training-2": "问学员关单前要在原单留下哪两项记录，再核对第 04 步答案。",
  checklist: "抽查关单记录时，同时确认反馈时间和反馈渠道。",
  "mobile-1": "现场查阅第 04 步的两项记录要求。点击预览打开竖版原图。"
};
function showKit(key) {
  const variant = key === "old" || key === "academy";
  kitSheet.value = variant ? "role-1-1" : key;
  kitButtons.forEach(button => button.setAttribute("aria-pressed", String(button.dataset.kit === key)));
  const title = kitSheet.selectedOptions[0].textContent;
  const version = (key === "academy" ? "云舟学院" : "云舟服务中心") + (key === "old" ? " · V1.0" : " · V1.1");
  const path = "企业套图/" + key;
  find("#kit-version").textContent = version;
  find("#kit-title").textContent = title;
  find("#kit-note").textContent = kitNotes[key];
  find("#kit-full img").alt = title + " · " + version;
  find("#kit-full img").src = path + ".webp";
  find("#kit-full").href = find("#kit-png").href = path + ".png";
  find("#kit-svg").href = path + ".svg";
}
kitSheet.addEventListener("change", () => showKit(kitSheet.value));
kitButtons.forEach(button => button.addEventListener("click", () => showKit(button.dataset.kit)));

const walks = {
  flow: ["客户工单如何升级与关闭", 4, "第 2 步选择资料不全，退回一线补齐后重提。再选资料齐全，核对关单前的两项记录。",
    "把工单制度做成离线交互演示，资料不全时允许退回补齐"],
  software: ["怎样下载 A4 工单讲义", 3, "试试放大红框中的控件。若看不到打印 PDF，回到第 1 步重选纸型。截图只供演练，实际下载请到多端图解区。",
    "把附件中的同版截图做成软件操作演示，逐步标注控件位置、预期结果和失败时的返回路径"],
  assembly: ["三层色块怎样叠合", 3, "对照每层的长宽厚，逐步放下中板、顶板。用上一步查看分离位置。教学示意未经工程审签，间距不代表尺寸。",
    "按附件给出的板件长宽厚和叠放顺序做离线装配演示，保留编号、尺寸和待复核标记"]
};
const walkTabs = document.querySelectorAll("[data-walk]");
walkTabs.forEach(button => button.addEventListener("click", () => {
  const kind = button.dataset.walk;
  const [title, count, note, prompt] = walks[kind];
  const dir = "动态演示/" + kind + "/";
  walkTabs.forEach(tab => tab.setAttribute("aria-pressed", String(tab === button)));
  const video = find("#walk-video");
  video.pause();
  video.poster = dir + "step-02.webp";
  video.src = dir + "demo.mp4";
  video.setAttribute("aria-label", title + " · 主线短片");
  find("#walk-type").textContent = button.textContent + " · " + count + " 步";
  find("#walk-title").textContent = title;
  find("#walk-note").textContent = note;
  find("#walk-open").href = find("#walk-html").href = dir + "play.html";
  find("#walk-gif").href = dir + "preview.gif";
  find("#walk-mp4").href = dir + "demo.mp4";
  find("#walk-spec").href = kind === "flow" ? "企业套图/current.json" : dir + "spec.json";
  find("#walk-source").href = dir + "sources.md";
  find("#walk-svg").href = dir + "step-02.svg";
  find("#walk-request").textContent = "用 $jk-smart-diagram " + prompt + "，另交付主线 MP4、GIF、逐步 SVG 和来源索引。";
  find('[aria-controls="walk-request"] span').textContent = "复制指令";
}));
