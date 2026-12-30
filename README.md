# Web UI 自动化测试框架

基于 Python、Playwright 和 Pytest 的 Web UI 自动化测试骨架，采用 POM 页面对象模型，集成 Allure 测试报告与 Loguru 日志。

当前交付包含框架能力和三个业务用例：**TC001 用户登录**、**Cart001 购物车**、**Order001 购物车（结算取消）**（SauceDemo）。`testcases/test_framework_smoke.py` 和 `pages/smoke_page.py` 仍是验证框架链路的自检示例，不是业务测试。可复用的登录态保存流程和更多业务用例尚未实现。

## 环境要求

- Python 3.11 或更高版本。
- Java 与 Allure Commandline：用于把 Allure 原始结果生成 HTML。只安装 `allure-pytest` 不会生成 HTML 报告。解压官方 Allure 发布包后，把其中的 `bin` 目录加入 `PATH`，并确认 `allure --version` 可执行。
- Chromium 浏览器二进制：由 Playwright 单独安装，不等同于安装 `playwright` Python 包。
- 默认使用有头模式，需要可用的桌面会话；无桌面的 CI 环境请设置 `HEADLESS=true`。
- 运行 TC001、Cart001、Order001 需要能访问被测网站 `https://www.saucedemo.com/`；缺少网络时这些用例会失败，框架自检不受影响。

本次实际验证环境为 Python 3.11.9、Pytest 9.2.0、Playwright 1.66.1、allure-pytest 2.17.0、Loguru 0.8.0、Allure CLI 2.46.2、Chromium 和 SauceDemo 在线站点。

## 快速开始

在项目根目录打开 PowerShell：

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m playwright install chromium
allure --version
python run.py
```

如果系统不允许执行 PowerShell 激活脚本，可以不做激活，直接使用虚拟环境中的解释器：

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m playwright install chromium
.\.venv\Scripts\python.exe run.py
```

macOS 或 Linux：

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m playwright install chromium
allure --version
python run.py
```

运行结束后会打开一个有头 Chromium 窗口，执行框架自检、TC001 用户登录、Cart001 购物车和 Order001 购物车结算取消。框架自检不访问网络；三个业务用例会访问 `https://www.saucedemo.com/`。命令行最后会输出 Allure 报告路径。

**默认报告已使用 Allure 官方单文件模式，可以直接双击 `reports\allure-report\index.html` 查看，不需要启动服务。** 单文件模式通过 `allure generate --single-file` 生成，页面所需的数据、脚本和样式都嵌入在同一个 HTML 中。当前 Allure CLI 2.46.2 已验证支持该选项；旧版本若提示未知参数，请升级 Allure CLI。

如果使用 `--multi-file` 生成传统多文件报告，则**不能直接双击 `index.html`**，必须通过 HTTP 服务访问，否则会空白、资源加载失败或返回 500。当前工作区已把 Allure CLI 放在 `.tools/allure-2.46.2/`，可直接执行：

```powershell
.\.tools\allure-2.46.2\bin\allure.bat open reports\allure-report
```

命令启动本地预览服务后会打印访问地址（默认 `http://127.0.0.1:4040`），在浏览器中打开该地址即可。若已把 Allure 的 `bin` 目录加入 `PATH`，也可以使用 `allure open reports/allure-report`。预览时保持该终端窗口运行，查看完成后按 `Ctrl+C` 停止。

不想使用 Allure CLI 的预览命令时，也可以用 Python 内置静态服务器托管同一个报告目录，然后访问打印出的地址：

```powershell
python -m http.server 8765 --bind 127.0.0.1 --directory reports/allure-report
# 浏览器打开 http://127.0.0.1:8765/
```

如果使用了 Chromium 以外的浏览器，需要安装对应二进制，例如 `python -m playwright install firefox`，并设置 `BROWSER=firefox`。

如果不想修改系统 `PATH`，也可以把官方 Allure 发布包解压到项目的 `.tools/allure-<版本>/`。`run.py` 在 `PATH` 中找不到 `allure` 时，会自动查找 `.tools/allure-*/bin/allure`（Windows 也支持 `.bat` 和 `.cmd`）。`.tools/` 已被 Git 忽略；此目录不随代码仓库分发，换一台机器后仍需自行安装 Allure CLI。

## 常用执行方式

所有命令均在项目根目录、已安装依赖的环境中执行。日常运行优先使用 `run.py`：

```powershell
# 执行全部用例并生成 HTML
python run.py

# 生成传统多文件报告（需要通过 HTTP 服务查看，不能直接双击 index.html）
python run.py --multi-file

# 只执行指定文件或目录
python run.py testcases/test_framework_smoke.py
python run.py testcases/test_login.py
python run.py testcases/test_cart.py
python run.py testcases/test_order.py

# 关键字或标记过滤
python run.py -k smoke
python run.py -m smoke
python run.py -m login
python run.py -k tc001
python run.py -m cart
python run.py -k cart001
python run.py -m order
python run.py -k order001

# 执行全部用例，但只保留 Allure 原始结果，不生成 HTML
python run.py --no-report
```

高级调试可以直接使用 Pytest，但直接执行 `pytest` 不会自动生成 Allure HTML，也不会清理旧的报告文件。需要原始 Allure 结果时自行传入输出目录：

```powershell
python -m pytest -vv -k tc001 --alluredir=reports/allure-results --clean-alluredir
allure generate reports/allure-results -o reports/allure-report --single-file --clean
```

`run.py` 的行为：

- 每次开始前清理并重建 `reports/allure-results` 和 `reports/allure-report`，避免新旧结果混在一起。
- 默认调用 `allure generate --single-file`，生成的 `reports/allure-report/index.html` 可直接双击打开；传入 `--multi-file` 时改为生成需要 HTTP 托管的传统多文件报告。
- 测试失败时仍尝试生成报告，并保留 Pytest 的非零退出码。
- 测试通过但 Allure CLI 缺失或报告生成失败时，保留原始结果、输出修复提示并返回非零。
- 查找 Allure 的顺序是 `PATH` 优先，其后是项目内可选的 `.tools/allure-*/bin/` 目录。
- `--no-report` 跳过 Allure CLI 调用；Allure 原始结果仍然保留。
- 没有收集到测试时不视为成功。

## 已有测试

| 用例编号 | 用例名称 | 位置 | 标记 | 说明 |
| --- | --- | --- | --- | --- |
| TC001 | 用户登录 | `testcases/test_login.py` | `login` | SauceDemo 有效账号登录，需要网络 |
| Cart001 | 购物车 | `testcases/test_cart.py` | `cart` | 加购 Sauce Labs Backpack 并在购物车核对商品信息，需要网络 |
| Order001 | 购物车 | `testcases/test_order.py` | `order` | 填写结算信息后在订单确认页取消，验证订单未提交，需要网络 |
| 无 | 框架自检 | `testcases/test_framework_smoke.py` | `smoke` | 本地静态页面，不访问网络，不是业务用例 |

TC001 对应步骤：

1. 打开 `https://www.saucedemo.com/`。
2. 确认进入登录页面并显示登录表单。
3. 输入 `standard_user` 和 `secret_sauce`。
4. 点击登录按钮。
5. 断言地址进入 `/inventory.html`，页面显示 `Products`、菜单按钮和商品列表。

TC001 的账号保存在 `testdata/login_data.json`。这是 SauceDemo 官方公开的演示账号，仅用于该演示站点；不要把真实系统密码提交到版本库。用例在测试函数内部通过 `_load_standard_user()` 读取数据，不使用携带密码的 Fixture 参数，避免 pytest 在失败堆栈中打印 Fixture 值；同时不把密码作为 Allure 步骤参数，运行时日志和报告附件不会记录输入值。

Cart001 对应步骤：

1. 打开 `https://www.saucedemo.com/`。
2. 使用同一个标准演示账号登录，确认进入 `/inventory.html`。
3. 在商品列表中定位 `Sauce Labs Backpack`，点击该商品对应的 `Add to cart`，确认购物车徽标显示 `1`。
4. 点击购物车图标进入 `/cart.html`，确认购物车页面标题为 `Your Cart`、购物车内只有 1 件商品，并核对商品名称为 `Sauce Labs Backpack`、单价为 `$29.99`、数量为 `1`。

Cart001 的预期商品信息保存在 `testdata/cart_data.json`。用例复用 `LoginPage` 和 `InventoryPage`，并通过新增的 `CartPage` 断言购物车内容。测试数据统一由 `common.testdata.load_json` 读取。

Order001 对应步骤：

1. 打开 `https://www.saucedemo.com/`。
2. 使用同一个标准演示账号登录。
3. 将 `Sauce Labs Backpack` 加入购物车，确认徽标显示 `1`。
4. 进入购物车，核对商品存在且只有 1 件。
5. 点击 `Checkout` 进入 `/checkout-step-one.html`。
6. 填写姓名和邮编后继续，进入 `/checkout-step-two.html` 的 `Checkout: Overview` 页面，确认订单中商品名称和单价正确。
7. 在订单确认页点击 `Cancel`（不点击 `Finish`），确认页面返回 `/inventory.html`、未出现订单成功提示、购物车徽标仍为 `1`，再次进入购物车确认商品仍在。

Order001 的测试商品和虚构结算信息保存在 `testdata/order_data.json`。用例复用 `LoginPage`、`InventoryPage`、`CartPage`，并通过 `CheckoutPage` 完成结算信息填写、订单确认和取消操作。

## 配置项

通过环境变量配置，不需要修改代码。布尔值支持 `true/false`、`1/0`、`yes/no`、`on/off`。

| 环境变量 | 默认值 | 说明 |
| --- | --- | --- |
| `BROWSER` | `chromium` | `chromium`、`firefox` 或 `webkit` |
| `HEADLESS` | `false` | 默认有头；设为 `true` 可在无桌面环境执行 |
| `SLOW_MO_MS` | `0` | 放慢 Playwright 操作，便于观察；不应用来等待元素 |
| `DEFAULT_TIMEOUT_MS` | `10000` | 操作、导航和公共断言使用的超时 |
| `VIEWPORT_WIDTH` | `1440` | 视口宽度 |
| `VIEWPORT_HEIGHT` | `900` | 视口高度 |
| `BASE_URL` | 未设置 | 站点根地址，供页面对象使用相对地址导航 |
| `AUTH_STORAGE_STATE` | 未设置 | Playwright `storage_state` JSON 文件路径；相对路径从项目根目录解析 |
| `SCREENSHOT_ON_FAILURE` | `true` | 测试准备或执行失败时是否保存截图 |
| `LOG_LEVEL` | `INFO` | Loguru 文件和控制台日志级别 |

PowerShell 示例：

```powershell
$env:HEADLESS = "true"
$env:DEFAULT_TIMEOUT_MS = "15000"
$env:BASE_URL = "https://example.test"
python run.py
```

配置错误会在启动浏览器前直接报错，并指出有问题的变量。`BASE_URL` 只接受完整的 `http(s)` 地址；页面对象调用 `goto("/path")` 前必须配置它，传入完整 URL 或本地文件 URI 则不需要。

## 目录与分层

```text
common/       浏览器生命周期、BasePage 公共动作、公共断言、截图、日志、路径和测试数据读取
config/       环境变量读取与校验
fixtures/     浏览器/上下文/页面 Fixture，以及页面对象工厂
pages/        页面对象；每个真实页面一个文件（LoginPage、InventoryPage、CartPage、CheckoutPage、SmokePage）
testcases/    测试用例，按业务模块组织（TC001 用户登录、Cart001 购物车、Order001 购物车、框架自检）
testdata/     login_data.json、cart_data.json、order_data.json、本地自检页面和可选的登录态文件
logs/         Loguru 日志文件
reports/      Allure 原始结果、HTML 报告和截图
conftest.py   注册 Fixture、初始化日志、记录测试结果和采集失败截图
pytest.ini    Pytest 基础配置和标记
run.py        执行测试并生成 Allure HTML 的统一入口
```

关键设计：

- 一次运行共用一个浏览器；每个测试使用独立浏览器上下文和页面，隔离 Cookie、Local Storage 和页面状态。
- 页面动作使用 Playwright 的自动等待；断言使用 Web-first 的 `expect`，超时统一取自配置，不使用固定 `sleep`。
- 失败截图在页面关闭前采集，并直接附加到失败用例的 Allure 结果。截图或附件失败只记录警告，不覆盖原始断言错误。
- 测试准备或执行失败都会触发截图；没有活动页面（例如浏览器启动失败）时不会伪造截图。
- 日志同时写入控制台和 `logs/run_<时间>_<进程号>.log`。日志文件使用 UTF-8，按大小轮转，保留 14 天。填写动作只记录定位器，不记录输入值。
- Allure 的 `@allure.step` 装饰器会自动记录函数参数；包含密码等敏感参数的方法不要直接加带参数记录的步骤装饰器。TC001、Cart001、Order001 用无参数的 `with allure.step(...)` 组织步骤，页面对象只调用 `BasePage.fill`，避免密码进入报告参数。
- 每个 Pytest 进程使用自己的日志文件。本期面向单进程顺序执行，不支持 pytest-xdist 并行。

## 扩展页面、Fixture 和测试

### 1. 新增页面对象

每个真实页面在 `pages/` 下新增一个类，继承 `BasePage`。定位器和页面动作都留在页面对象内，测试不直接拼选择器或调用 Playwright 动作。

以下仅为写法示意，不对应实际业务页面：

```python
# pages/example_page.py
from playwright.sync_api import Locator

from common.base_page import BasePage


class ExamplePage(BasePage):
    @property
    def heading(self) -> Locator:
        return self.page.get_by_role("heading", level=1)

    @property
    def query_input(self) -> Locator:
        return self.page.get_by_label("查询内容")

    def open(self) -> None:
        self.goto("/")

    def search(self, keyword: str) -> None:
        self.fill(self.query_input, keyword)
        self.press(self.query_input, "Enter")
```

优先使用角色、标签、测试 ID 等语义定位器。`BasePage` 已封装 `goto`、`click`、`fill`、`press`、`select_option`、`get_text`、`get_url`、`get_title` 和 `screenshot`。页面类通常不需要重写 `__init__`；如果确实需要，应保留 `(self, page, base_url=None)` 并调用父类构造。

### 2. 提供页面 Fixture

在测试模块或 `fixtures/pages.py` 中通过工厂创建页面对象：

```python
import pytest

from pages.example_page import ExamplePage


@pytest.fixture
def example_page(page_factory):
    return page_factory(ExamplePage)
```

登录态测试使用 `authenticated_page_factory` 替代 `page_factory`。工厂会自动注入当前页面和 `BASE_URL`。

### 3. 编写测试

测试只负责业务步骤编排和断言。可复用 `common.assertions` 中的 `assert_visible`、`assert_text`、`assert_contains_text`、`assert_count`、`assert_url` 和 `assert_title`：

```python
import pytest

from common.assertions import assert_visible


@pytest.mark.smoke
def test_example_page(example_page) -> None:
    example_page.open()
    assert_visible(example_page.heading)
```

真实业务用例按模块放入 `testcases/`，使用已有页面对象；上面的示例仅说明写法。现有业务用例可参考 `testcases/test_login.py`（TC001）、`testcases/test_cart.py`（Cart001）和 `testcases/test_order.py`（Order001）：登录用例使用 `LoginPage`、`InventoryPage`，购物车用例新增 `CartPage`，订单取消用例继续复用这些页面对象并新增 `CheckoutPage`。

## 使用登录态

登录态通过 Playwright 原生 `storage_state` 文件复用，不需要把真实系统的用户名、密码或 Token 写进框架。TC001、Cart001、Order001 中的 SauceDemo 演示账号是公开测试数据，不等同于登录态复用：

```powershell
$env:AUTH_STORAGE_STATE = "testdata/auth/state.json"
python run.py
```

需要登录态的测试请求 `authenticated_page_factory`：

```python
@pytest.fixture
def authenticated_example_page(authenticated_page_factory):
    return authenticated_page_factory(ExamplePage)
```

普通测试使用匿名上下文，不要把 `AUTH_STORAGE_STATE` 配置成全局必需。只有请求了登录态 Fixture 的测试，才会在变量未设置、文件不存在、无法解析或不是 JSON 对象时在准备阶段明确失败；普通测试不受影响。

框架只负责**加载**已有登录态，不包含自动获取、刷新或保存登录态的通用流程。TC001、Cart001、Order001 直接执行页面登录，不会生成供其他用例复用的状态文件；如需复用，可在登录 Fixture 中把上下文保存为状态文件：

```python
storage_path = project_root / "testdata" / "auth" / "state.json"
context.storage_state(path=str(storage_path))
```

状态过期或失效由业务页面验证。`testdata/auth/*.json` 已加入 `.gitignore`；不要提交、打印或附加这类文件，它们可能包含有效的会话凭据。

## 报告与日志

| 产物 | 位置 | 说明 |
| --- | --- | --- |
| Allure 原始结果 | `reports/allure-results/` | 每次正式运行前清理；失败运行也会保留 |
| Allure HTML | `reports/allure-report/index.html` | 默认是单文件报告，可直接双击打开；需要 Allure CLI 生成 |
| 失败截图 | `reports/artifacts/failures/` | 保存并附加到失败用例 |
| 主动截图 | `reports/artifacts/screenshots/` | `page.screenshot(...)` 的默认目录 |
| 运行日志 | `logs/run_*.log` | UTF-8，按时间命名 |

报告生成器不可用时会保留原始结果并返回非零。安装并配置 Allure CLI 后，可直接在已有结果上补生成：

```powershell
allure generate reports/allure-results -o reports/allure-report --single-file --clean
```

如果不想使用单文件而希望托管传统多文件报告，使用 `python run.py --multi-file`，或手动执行 `allure generate reports/allure-results -o reports/allure-report --clean`，再按上方 HTTP 预览方式查看。

截图、日志和报告目录中的运行产物都被 `.gitignore` 排除，只保留占位文件。每次运行会重建 Allure 结果和 HTML 目录，因此不保留历史趋势数据。

## 常见问题

**提示找不到浏览器可执行文件**

执行 `python -m playwright install chromium`；升级 `playwright` 版本后需要重新安装匹配的浏览器。

**有头浏览器没有出现或启动失败**

确认当前环境有桌面会话。服务器或 CI 可设置 `HEADLESS=true`；不要在没有显示环境时仍使用默认有头模式。

**双击 `index.html` 后空白、报错或提示 HTTP 500**

先确认报告是否由默认的 `python run.py` 生成；默认单文件报告可以直接双击。如果报告是用 `--multi-file` 或旧版本多文件方式生成的，就必须通过 HTTP 服务访问，不能双击或使用普通文件预览。

**测试执行成功，但退出码非零**

先看是否提示 Allure CLI 缺失或报告生成失败。`python run.py --no-report` 可只保留原始结果；配置好 Allure 后用已有结果手动生成 HTML。

**相对地址导航提示未配置 BASE_URL**

设置 `BASE_URL`，或在页面对象中传入完整 URL。本地文件可使用 `Path.as_uri()`。

**需要只调试某一条用例**

使用 `python run.py -k 关键字 --no-report`，或直接调用 `pytest -vv -k 关键字`。直接调用 `pytest` 不会自动生成 HTML。

**需要运行多线程并行或接入 CI**

当前骨架未包含 `pytest-xdist`、视频或 Trace、CI 配置；如后续引入并行，需要同时调整每进程日志和 Allure 结果目录，避免相互覆盖。
