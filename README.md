# AXI Matrix UVM · Windows 回归脚本

在 Windows 上使用 Verilator 和 Accellera UVM 运行 AXI4 2 Master / 3 Slave 教学项目。脚本读取原工程的测试列表，缓存编译结果，按随机种子保存每个用例的日志和 Scoreboard 汇总。

**需要自行取得原工程。** 教学项目来自 [bc宝懂一点IC 的 B 站课程](https://www.bilibili.com/video/BV1uPGE6iEfw/)。本仓库只提供独立的 Windows 运行脚本、复现说明及本地实验结果。原作者的 RTL、UVM 验证平台、课件及第三方工具均未收录。

## 运行环境

本地验证使用 Windows、Python 3.8.8、Verilator 5.054、Accellera UVM 2020.3.2 和 MinGW-w64 UCRT64 G++。脚本启用计时与断言，定义 UVM_NO_DPI。编译器需支持 C++20，工具链目录需要包含依赖 DLL、Verilator 头文件及运行库源码。

将下列两个目录与仓库放在同一盘符，确保可以写入。路径示例可按本机情况调整。

~~~text
D:\lab\uvm-local\
  uvm\src\uvm_pkg.sv
  win-tools\ucrt64\bin\verilator_bin.exe
  win-tools\ucrt64\bin\g++.exe
  win-tools\ucrt64\share\verilator\include\
D:\lab\axi_full_2m3s_uvm_code\
  filelist.f
  run_all.do
  rtl\
  tb\
~~~

在仓库目录打开 PowerShell，先设置环境变量，再运行测试。

~~~powershell
$env:UVM_LOCAL = 'D:\lab\uvm-local'
$env:AXI_PROJECT = 'D:\lab\axi_full_2m3s_uvm_code'
python run_win.py axi_smoke_single_rw_test
python run_win.py all --seed 12345
python run_win.py all --seed 1
python run_win.py axi_master_backpressure_test --seed 12345
~~~

默认从仓库上级的 uvm-local 和仓库内的 axi_full_2m3s_uvm_code 加载依赖。使用默认布局或已在系统中配置变量时，可双击 Run-Smoke.cmd 或 Run-AXI.cmd。首次编译需要数分钟，工具链更新后可使用 --rebuild 重新调用生成和构建流程。

## 实验结果

| 种子 | 通过 | 失败 | 明细 |
|---|---:|---:|---|
| 1 | 12 | 3 | [汇总](results/all_seed_1_summary.txt) |
| 12345 | 12 | 3 | [汇总](results/all_seed_12345_summary.txt) |

两个种子下均有下游反压、主设备反压、死锁压力三个用例出现 Scoreboard 比对失败。根因尚未确认，压力用例失败本身不能证明发生死锁。12/15 是测试通过数，功能覆盖率需要单独统计。

脚本在原工程下生成 build_win 和 logs/windows。同名用例使用相同种子再次运行时会覆盖对应日志。每个仿真进程超时限制为 60 秒。通过条件包括进程正常退出、目标测试启动、UVM_ERROR 和 UVM_FATAL 均为零、Scoreboard 有成功检查且无失败。冒烟测试额外要求一写一读。任一用例失败时脚本返回非零退出码。

## 许可

本仓库自有脚本与说明采用 [MIT 许可](LICENSE)。课程材料及工具的权利归各自作者所有。
