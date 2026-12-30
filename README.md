# TavernModels

[TavernPilot](https://tavern-pilot.jdscript.app) 的酒馆 AI 提示所用的模型。App 自带一个，也可以在设置里换成这里的其他模型；默认自动使用推荐的那个，下一局开始生效。

- 模型是每个 Release 里的 `networks.onnx`：打牌的、模仿真人的、估名次的三个网络，计算图也在里面。另外只有卡牌编号、输入是哪些数，和几道编出来的题与答案，没有录像或账号。
- `index.json` 是目录，App 只读它。每个模型一项：

| 字段 | 内容 |
| --- | --- |
| `name` | 名字，也是 Release 的 tag |
| `layout` | 哪些版本的组件能用。由组件自己报出，说的是输入和输出；不同就不能换，也不会显示 |
| `sha256`、`size`、`urls` | 文件的校验和、字节数、下载地址，几个地址是同一份文件 |
| `published` | 发布日期 |
| `description` | 一两句说明，`zhCn` 和 `enUs` |
| `tags` | 简短的标签，如 `season15`、`solo` |
| `training` | 哪次训练的第几轮 |
| `results` | 考试成绩：平均名次和前四比例。考试是和录像里的阵容同桌，只能在模型之间比较，不代表真人对局的成绩 |
| `link` | 更多说明，默认是 Release 页面，有公开的训练记录时可以换成它 |

同一个 `layout` 里排在最前面的是推荐的。

## 网络变了还能用吗

- 网络内部随便改：直接发布，现有的 App 都能用。
- 改了输入或输出，比如要多看几个数：`layout` 会变，要先随 App 更新组件。旧版 App 留在它能用的最后一个模型。

文件里带着几道题和训练时的答案。组件每次载入都先答一遍，对不上就拒绝，App 继续用原来的。

## 发布

需要 Python 3、能写这个仓库的 `gh` 登录，以及要用这份权重的组件。先写 `models/<名字>.json`（`description`、`tags`、`training`、`results`，可以加 `link`），再运行：

```sh
python3 publish.py <networks.onnx> --program <组件目录>/tavern-advisor
```

加 `--optional` 时只供选择，不作为推荐。脚本用这个组件启动一次，名字、`layout` 和 SHA-256 都以组件报出的为准；然后建 Release、更新目录、推送。App 每 6 小时看一次，也可以在设置里手动检查。

撤回：从 `index.json` 去掉那一项再推送。已发布的 Release 不改、不删，旧版 App 可能还在用。
