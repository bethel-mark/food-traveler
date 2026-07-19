# 安装说明

`~/.codex/skills/` 是只读(沙盒内),本 skill 放在 workspace。两种方式:

## 方法 1:本地直接拷贝(最快)

```bash
cp -R /Users/a1234/Documents/UZI/00-archive/05-IOPH-JLP/food-traveler-skill \
      ~/.codex/skills/food-traveler
```

## 方法 2:从 GitHub 安装(推荐,推上去后)

```bash
~/.codex/skills/.system/skill-installer/scripts/install-skill-from-github.py \
  --repo bethel-mark/food-traveler --path food-traveler
```

## 验证

```bash
ls ~/.codex/skills/food-traveler/SKILL.md
# 应该输出: ~/.codex/skills/food-traveler/SKILL.md
```

下次 thread 说"做个 X 美食之旅"自动激活。
