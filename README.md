![沐光影像 · Cinema Skills · 《夜航 09》14.04 秒画面](cover.jpg)

# 沐光影像 · Cinema Skills

**让 Codex 帮你剪一条片，或在 Blender 里做一组镜头。** 说清楚想让观众看见什么，剩下的从选素材、定机位到试渲、审片，都可以分步完成。

[安装与试用](#安装与试用)　·　[影片剪辑](skills/mulight-film-edit/SKILL.md)　·　[Blender 三维](skills/mulight-blender/SKILL.md)　·　[剪辑案例](skills/mulight-film-edit/references/cases.md)　·　[三维案例](skills/mulight-blender/references/cases.md)　·　[实测与限制](#实测与限制)

| 影片剪辑 · Film Edit | 三维影像 · Blender |
|:---|:---|
| ![留灯 · 深空回信](skills/mulight-film-edit/references/frames/letter-1.jpg) | ![夜航 09](skills/mulight-blender/references/frames/night-3.jpg) |
| **$mulight-film-edit**　素材筛选、节奏、声音、字幕、局部返修与导出检查 | **$mulight-blender**　机位、模型、材质、灯光、运动、渲染与工程复查 |
| [剪法](skills/mulight-film-edit/references/direction.md) · [声音与字幕](skills/mulight-film-edit/references/sound.md) · [工具与返修](skills/mulight-film-edit/references/delivery.md) | [摄影](skills/mulight-blender/references/camera.md) · [造型与布光](skills/mulight-blender/references/look.md) · [运动](skills/mulight-blender/references/motion.md) · [渲染](skills/mulight-blender/references/render.md) |

> **想先看效果？** 下载并解压整个仓库，双击根目录的 `index.html`。在「镜头放映室」切换 6 部作品、19 张实片截图，点击秒数查看同一部片的不同画面，复制对应的创作指令。页面离线运行，GitHub 文件预览只显示 HTML 源码。

## 安装与试用

### 第一步 · 复制给 Codex

用有权限的 GitHub 账号访问仓库，或者下载 ZIP，解压后让 Codex 打开该目录。把下面这段话发给 Codex。只需一个技能时删去另一个名称。

~~~text
请安装沐光影像的两个 Codex Skills。
优先使用我打开的完整解压目录，否则从 https://github.com/HeyMulight/mulight-cinema-skills 获取。
将 skills/mulight-film-edit 和 skills/mulight-blender 两个完整目录安装到我的个人 Codex Skills 目录。
先检查同名版本，不覆盖已有文件。安装后核对 SKILL.md、agents、references、assets 和 scripts 是否齐全。
不要自动安装其他软件，也不要改动我的项目。
~~~

**成功标志**　重新启动 Codex，在新对话输入 `$mulight`，可找到两个技能。安装只复制技能文件。执行任务时，脚本与本机应用会读取你指定的素材，在新的输出位置写入文件。

<details>
<summary>没有自动安装入口，或想手动安装</summary>

1. 在仓库页面点 Code → Download ZIP。解压后打开 skills。
2. 找到两个与上面同名的文件夹。复制完整文件夹到个人技能目录。常见位置是 Windows 的 `%USERPROFILE%\.codex\skills` 或 macOS、Linux 的 `~/.codex/skills`。自定义了 CODEX_HOME 时用其下的 skills。
3. 检查路径形如 `skills/mulight-film-edit/SKILL.md`，避免多套一层 skills 或仓库名。如果已有同名目录，先备份到技能目录外。
4. 重启 Codex。更新时只替换已备份的对应目录。移除时可把这两个目录移到技能目录外，保留生成的成片和工程。

</details>

### 第二步 · 试一个真实任务

**有现成素材，想剪成片**

~~~text
$mulight-film-edit 把这批素材剪成一条 30 秒的产品短片。第一镜让我看到产品最有意思的动作，
中间交代它怎样解决问题，结尾完整演示一次。音乐不要盖住人声。给我成片和可修改的剪辑表。
~~~

**没有素材，想先体验三维**

~~~text
$mulight-blender 用自带棚拍练习生成可编辑的旋钮工程。
渲染第 1、35、54 帧，检查底座是否完整、绿色指示条有没有转到目标刻度。
暂时不用渲完整动画。告诉我哪盏灯影响顶盖的反光。
~~~

**只想改一个地方**

~~~text
$mulight-film-edit 只把产品亮相多留 6 帧，总时长不变。检查后面的字幕、动作音和音乐落点。
先告诉我从哪里腾出这 6 帧，保留原版本，给我改前改后同一起点的对照。
~~~

### 第三步 · 看交付

预览图和技术报告各有用途。剪辑先按原速看，再关声看画面、关画看声音。三维先对同一机位的关键帧，再检查连续运动。需要原生工程时明确指定软件和版本。确认能重新打开、找到素材并独立修改轨道或对象。

## 六部作品，六个现场问题

这些历史作品用来拆解视觉方法。截图按取样时刻排列，不能单凭静帧判断音质、帧间连续性或推断原工程参数。每部作品的手册都包含观察方法、一次可操作的试验和可复制的任务。

| [听球猜材质](skills/mulight-film-edit/references/cases.md) | [生死27秒](skills/mulight-film-edit/references/cases.md) | [留灯 · 深空回信](skills/mulight-film-edit/references/cases.md) |
|:---|:---|:---|
| ![球体揭晓](skills/mulight-film-edit/references/frames/glass-3.jpg) | ![俯视遮挡](skills/mulight-film-edit/references/frames/crossing-2.jpg) | ![地球弧线](skills/mulight-film-edit/references/frames/letter-3.jpg) |
| 固定画面、只换声音，怎样避免提前泄露答案？ | 在什么时刻切到俯视图，观众才会主动寻找第二辆车？ | 用相同的轮廓，让观众意识到自己回到了起点。 |

| [夜航 09](skills/mulight-blender/references/cases.md) | [飞越东方之门](skills/mulight-blender/references/cases.md) | [六境 · 世界建筑](skills/mulight-blender/references/cases.md) |
|:---|:---|:---|
| ![夜航降落](skills/mulight-blender/references/frames/night-4.jpg) | ![玻璃幕墙](skills/mulight-blender/references/frames/gate-2.jpg) | ![暗廊框景](skills/mulight-blender/references/frames/atlas-1.jpg) |
| 用轮廓、雾和尾灯交代距离。 | 让观众感到速度，又不迷失方向。 | 从暗廊切到明亮庭院，让视线自然接上。 |

## 工具箱

| 想做的事 | 自带工具 | 成功标志 |
|---|---|---|
| 短片按表直切 | [roughcut.py](skills/mulight-film-edit/scripts/roughcut.py) · [输入示例](skills/mulight-film-edit/assets/assembly.csv) | MP4 粗剪与按帧记录的时间线表 |
| 看画面、查黑场与声音 | [review.py](skills/mulight-film-edit/scripts/review.py) · [审片表](skills/mulight-film-edit/assets/review.md) | 可离线查看的抽帧页与 JSON 报告 |
| 新建棚拍场景 | [studio.py](skills/mulight-blender/scripts/studio.py) · [试用步骤](skills/mulight-blender/references/render.md) | 4 秒时间线、可调灯光和相机的 Dial.blend |
| 查工程、试渲关键帧 | [check_scene.py](skills/mulight-blender/scripts/check_scene.py) · [镜头卡](skills/mulight-blender/assets/shot.md) | scene.json、指定帧 PNG 与渲染耗时 |

![旋钮练习 · Blender 实际渲染，帧 54](dial.jpg)

*这张图是随仓库提供的棚拍脚本生成的第 54 帧。可以单独调整相机、灯光、材料和旋钮角度。*

## 实测与限制

- 影片工具需要 Python 3.9 或更新版本，以及本机 FFmpeg 和 ffprobe。粗剪工具按你确认的区间直切，适合普通 SDR 素材，输出预览和剪辑表。复杂变速、分轨与调色要在实际剪辑软件中完成。示例把带声和静音片段组合为 115 帧，25 fps 下为 4.6 秒。已重新解码核对。
- 审片工具在 33 秒片段上检查过声音及画面。静止字幕和设计静音也可能触发提示，候选位置需要实际回看。只检查首条音频。抽帧不足以排除短暂错误。
- 三维工具用 Blender 5.3.1 后台进程验证，生成工程、重新打开并以 Cycles 试渲三帧。其他版本、第三方插件和 GPU 驱动请以本机试渲为准。脚本不安装 Blender，不接管已打开的工程。
- 只支持聊天、无法运行本地软件的环境可以借用方法和指令，不能直接运行这些工具。两个技能彼此独立，不要求安装沐光其他产品。
- **故障排查**　找不到技能先检查目录层级与重启。仓库显示 404 时先核对账号和访问权限。找不到程序时告诉 Codex 本机安装位置。输出目录已存在时换新目录。素材缺失、渲错相机或音画不同步，按[剪辑排查表](skills/mulight-film-edit/references/delivery.md)与[三维排查表](skills/mulight-blender/references/render.md)逐项定位。

---

**MULIGHT**　·　历史作品截图仅供技法参考。仓库不含历史视频原片、客户工程、私人声线和音乐素材。案例图不随技能使用自动获得再分发或商用许可。
