# TavernModels

[TavernPilot](https://tavern-pilot.jdscript.app) 的酒馆 AI 提示所用的网络权重。App 自带一份，打开“AI 提示”后会从这里取更新的，下一局开始使用。

- 权重是每个 Release 里的 `networks.safetensors`：打牌的、模仿真人的、估名次的三个网络。里面只有权重、卡牌编号和它学过哪些数，没有录像或账号。
- `index.json` 说明现在该用哪一份。`index` 是一段 JSON 文字，`signature` 是对这段文字的 Ed25519 签名；公钥写在 TavernLink 里，签名不对就不用。

索引里每种 `layout` 一项。`layout` 是组件给网络看哪些数、按什么顺序，由组件自己报出；只有相同的才能互换，所以旧版 App 会留在它能用的最后一份。

## 发布

需要 [uv](https://docs.astral.sh/uv/)、能写这个仓库的 `gh` 登录、签名私钥（`~/.config/tavernpilot/models.pem`），以及要用这份权重的组件：

```sh
uv run publish.py <networks.safetensors> --program <组件目录>/tavern-advisor
```

脚本用这个组件启动一次权重，名字、`layout` 和 SHA-256 都以组件报出的为准；然后建 Release、更新并签名索引、推送。App 每 6 小时看一次。

退回上一份：`git revert` 索引的那次提交再推送。已发布的 Release 不改、不删，索引里没有的旧文件可能还有人在用。
