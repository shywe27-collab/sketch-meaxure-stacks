# Sketch MeaXure Stacks

基于 [Sketch MeaXure](https://gitee.com/hubzyy/sketch-meaxure) 3.5.0 的非官方维护版，用于从 Sketch 导出网页标注。

## 3.5.3

- 修复新版 Sketch 创建标注样式时的 depends 报错。建议停用并存的 Fixed 旧版，避免快捷键冲突。

- 导出层叠和框架的尺寸、填充、描边、圆角及阴影。
- 合并渐变填充与色标的不透明度，单独保留图层不透明度。
- 在标注网页中按住 Option 点击，切换重叠图层。
- 保留旧版切图尺寸修复。

## 安装

从 Releases 下载 `Sketch MeaXure Stacks 3.5.3.sketchplugin.zip`，解压后双击插件安装。若尚未发布安装包，可按下方步骤构建。与原插件共用标识符，安装前建议备份旧版。更新后需要重新导出标注网页。

## 构建和测试

在仓库根目录运行，需要 Python 3.8+ 和 Node.js 18+。

```sh
python3 build_stacks.py
node test_stacks.js
```

构建脚本以仓库中的 Fixed Slice Size 插件为输入，修改打包后的 JavaScript 和 HTML，生成新版插件和 ZIP。请安装生成的 Stacks 版本。这里维护的是补丁脚本，原始 TypeScript 工程见上游项目。

测试使用模拟图层和网页渲染函数。发布前请在 Sketch 中实际导出并检查渐变透明度、重叠图层选择和切图尺寸。

## 致谢与许可

感谢 utom、Jebbs 和 hubzy。原项目采用 MIT 许可，见 [LICENSE](LICENSE)。
