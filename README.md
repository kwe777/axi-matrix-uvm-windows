# AXI Matrix 2M3S | SystemVerilog + UVM

两个 Master 接口访问三个独立的 4 KB 存储区。验证平台通过两个 Active Agent 发起并发读写，Monitor 采集握手事务，Scoreboard 按字节更新参考内存并比对读回数据。15 个测试覆盖地址路由、INCR 突发、WSTRB、Outstanding、乱序响应、反压与非法访问。

| 入口 | 内容 |
|---|---|
| [RTL](axi_full_2m3s_uvm_code/rtl/axi_2m3s_full_dut.v) | 32 位地址、32 位数据、4 位 ID，支持 4 字节 INCR 传输 |
| [UVM 环境](axi_full_2m3s_uvm_code/tb/env) | 两个 Agent 的连接、Scoreboard 与功能覆盖率 |
| [激励序列](axi_full_2m3s_uvm_code/tb/seq/axi_basic_sequences.svh) · [测试用例](axi_full_2m3s_uvm_code/tb/tests) | 定向读写与随机压力测试 |
| [QuestaSim 运行说明](axi_full_2m3s_uvm_code/README.md) | 进入源码目录后执行 `do run.do` 或 `do run_all.do` |
| [Windows 回归脚本](run_win.py) | 使用 Verilator 运行单个用例或全部回归 |

## Windows 运行环境

本地验证使用 Windows、Python 3.8.8、Verilator 5.054、Accellera UVM 2020.3.2 和 MinGW-w64 UCRT64 G++。脚本启用计时与断言，定义 UVM_NO_DPI。编译器需支持 C++20，工具链目录需要包含依赖 DLL、Verilator 头文件及运行库源码。

将下列两个目录与仓库放在同一盘符，确保可以写入。路径示例可按本机情况调整。

~~~text
D:\lab\uvm-local\
  uvm\src\uvm_pkg.sv
  win-tools\ucrt64\bin\verilator_bin.exe
  win-tools\ucrt64\bin\g++.exe
  win-tools\ucrt64\share\verilator\include\
D:\lab\axi-matrix-uvm-windows\axi_full_2m3s_uvm_code\
  filelist.f
  run_all.do
  rtl\
  tb\
~~~

在仓库目录打开 PowerShell，先设置环境变量，再运行测试。

~~~powershell
$env:UVM_LOCAL = 'D:\lab\uvm-local'
$env:AXI_PROJECT = (Resolve-Path .\axi_full_2m3s_uvm_code).Path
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

## 来源与许可

[原工程](axi_full_2m3s_uvm_code/) 来自 [bc宝懂一点IC 的 AXI SoC UVM 项目](https://www.bilibili.com/video/BV1uPGE6iEfw/)，经仓库维护者确认获准公开再发布。保留原作者署名，源码目录的 README 已更新。原工程版权归原作者，后续使用和再分发请遵循原作者授权。

根目录新增的 Windows 运行脚本和复现说明采用 [MIT 许可](LICENSE)。该许可不涵盖原工程和第三方工具。
