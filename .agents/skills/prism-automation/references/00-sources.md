# 官方资料索引与采集记录

所有内容取自 GraphPad 官方帮助（Prism 11 User Guide 的 “latest” 版本）与官方 FAQ，
并对照本机 Prism 8.0.2 自带的《Prism 8 User Guide》PDF（第 21 章 Scripts，P612–668）核对版本差异。

采集时间：2026-12-01。若官方页面更新，以页面当前内容为准，本目录视为快照。

## 入口页面

| 资料 | URL |
|---|---|
| Scripts 章节首页 | https://www.graphpad.com/guides/prism/latest/user-guide/using_scripts.htm |
| 全部脚本命令清单（FAQ 1648） | https://www.graphpad.com/support/faq/list-of-all-script-commands-for-graphpad-prism/ |
| 命令行开关 | https://www.graphpad.com/guides/prism/latest/user-guide/command_line_switches.htm |

`latest` 目前解析为 **Prism 11** 的用户指南；正文版权年份显示 1995–2019，内容是逐版本沿用的。

## 已递归采集的 Scripts 子页面（共 41 个主题）

按官方目录顺序，URL 均相对于上述章节首页：

```
overview.htm                                   脚本概览
althernatives_to_scripting.htm                 替代方案（PZFX）
using_example_scripts.htm                      示例索引
script_example_1__repeatedly_import_data.htm   示例 1 批量导入
script_example_2__monte_carlo_analysis.htm     示例 2 蒙特卡洛
script_example_3__import_several_files_onto_one_table.htm
script_example_4__open_a_template_and_import_data.htm
script_example_5__import_data_and_info_constants_from_the_script_file.htm
script_example_6__import_data_into_several_tables.htm
script_example_7__changing_the.htm
using_script_syntax.htm                        细节目录
commas_-brackets_-etc_-.htm                    语法与标点
general_commands.htm                           GoTo
row_and_column_numbers.htm                     行列编号
adding_comments_to_a_script.htm                注释
loops_and_simulations.htm                      循环 / Regenerate
using-variables-when-outputtin.htm             %F %X %S %N %%
creating_new_sheets.htm                        Duplicate* / CreateLayout
changing_data_tables.htm                       SetYReplicates / ClearTable
changing_graphs.htm                            标题 / 轴范围 / 配色
setting_the_default_drive_and_folder.htm       SetPath
opening_and_saving_prism_files.htm             Open / Save / Close
importing_data.htm                             Import / ImportLink
including_data_and_info_constants_in_the_script_file.htm
copy_and_paste.htm                             Copy / Paste
changing_info_constants.htm                    SetInfo / SetValueToInfo
exporting_a_graph_or_layout.htm                导出图像
exporting_data_results_or_info_tables.htm      ExportTable
writing_to_prism_text_html_xml_or_sql_tables.htm
writing_to_text_files.htm                      W* 命令
the_wblock_and_wtblock_command.htm             WBlock / WTBlock
using_send_to_microsoft_office.htm
special_purpose_commands.htm                   Exit / CreateLog 等
using_running_a_prism_script.htm
launching_a_script_from_prism.htm
launching_prism_from_applescript.htm           (Mac，暂不适用)
launching_a_prism_script_from_outside_prism_(windows).htm
using_using_prism_scripts_with_excel.htm
how_long_can_a_script_be_.htm                  64,000 字符上限
using_sharing_prism_within_a_lab.htm
locking_the_preference_file.htm                /C 开关
individual_preference_files.htm                /O 开关
templates_and_methods_files.htm                模板 / 方法 / 示例目录
```

另有与本 Skill 相关但不在 Scripts 章节的页面：

- 模板概念：https://www.graphpad.com/guides/prism/latest/user-guide/templates.htm
- 共享模板与文件位置：https://www.graphpad.com/guides/prism/latest/user-guide/templates_and_methods_files.htm

## 版本对照

- 官方网页 = Prism 11 文档
- 本机安装 = **Prism 8.0.2.263**（简体中文便携版）
- 离线核对 = 《Prism 8 User Guide》PDF 第 21 章

两者命令集合的差异见 [06-version-differences.md](06-version-differences.md)。
凡是 Prism 8 手册中不存在的命令，本目录都会显式标注「Prism 9+」。

## 查证原则

- 命令名、参数顺序、大小写选项一律照抄官方，不做“合理推测”。
- 官方没写清楚的行为，写「官方未说明」；本机实测得出的结论单独标「实测」。
- 实测只代表 Prism 8.0.2 简体中文便携版。
