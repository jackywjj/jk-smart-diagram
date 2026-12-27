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
