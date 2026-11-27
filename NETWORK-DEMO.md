# 3D 仓库与运输网点联动演示

主经营系统仍保留为 `tms-3d-full (3).html`。新增 `tms-3d-network-demo.html` 作为联动演示入口：它在同源 iframe 中打开原系统，并在进入 3D 仓库/全景视图后，将路线模块显示在 3D 场景下方。无需把近 1MB 的原始 HTML 重新上传，也不需要外部模型或第三方服务。

发布 `main` 分支到 GitHub Pages 后，演示入口为：

`https://yesi0410.github.io/tms-logistics-sim/tms-3d-network-demo.html`

路线模块地址：

`https://yesi0410.github.io/tms-logistics-sim/transport-control.html`

路线页读取同一浏览器来源下的 `bdvtc_tms_v1` 本机存档。它列出未发运需求和已发运运单；待发需求展示公路、铁路、航空的教学估算路线，已发运运单以存档中的实际运输方式为准。铁路/航空路线图和时效均为示意，不是实时调度、GPS 或真实承运报价。

若演示页没有自动切换到 3D 视图，请在嵌入的原系统导航里选择“3D全景 / 仓库沙盘”。
