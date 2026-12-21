# 课程板书来源索引

面向第一次接触 HTTP 缓存验证的开发者。授课顺序为「首次获取 → 重新验证 → 随堂判断」。SVG 的答案在独立 `teacher-answer` 图组，老师可先隐藏答案，讲解后再显示。

| 图上元素 | 来源 | 核验 |
| --- | --- | --- |
| 首次请求示例和 ETag | [RFC 9110 §8.8.3](https://www.rfc-editor.org/rfc/rfc9110.html#section-8.8.3) · [本地演示](etag-demo.py) | 实测 200，标签为 `"v1"`，有正文 |
| 条件 GET 与弱比较 | [RFC 9110 §13.1.2](https://www.rfc-editor.org/rfc/rfc9110.html#section-13.1.2) | 强标签相等及弱标签对照均返回 304 |
| 304 无正文 | [RFC 9110 §15.4.5](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.4.5) | 两次 304 正文长度均为 0 |
| 缓存复用或更新 | [RFC 9111 §4.3.3](https://www.rfc-editor.org/rfc/rfc9111.html#section-4.3.3) · [RFC 9111 §4.3.4](https://www.rfc-editor.org/rfc/rfc9111.html#section-4.3.4) | 板书假定客户端已存有可用于本次验证的缓存。演示核对响应，不测浏览器缓存实现 |

演示仅处理图中的单个标签场景。标签列表、星号、其他 HTTP 方法和其他条件请求头不在此课样例中。
