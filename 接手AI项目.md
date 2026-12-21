# 接手 AI 生成的项目

第一遍找运行边界，第二遍追一个功能，第三遍圈出最小改动和回归范围。示例中的目录、文件名和节选只描述当前项目。拿到新工程时，请按实物核对。

## 接手时先回答五个问题

1. 这个仓库交付几个程序？按前端、后端、桌面壳、固件、工具分别记录语言与框架。不要让依赖目录、构建产物或测试脚本决定主语言。
2. 实际启动命令是什么？从 README 和构建目标跟到应用入口，交叉核对依赖、启动调用与导入。只有后缀时把判断标为待确认。
3. 找一个可复现的操作，例如点击查询。定位页面或命令入口，跟到事件处理、接口、业务规则、数据来源，再沿返回方向找到显示位置。
4. 需求改变了什么？先区分文案、样式、规则、接口、存储和交付。为每个候选文件标注“修改”“只查阅”或“重新生成”。共享组件还要查其他调用方。
5. 怎么知道改对了？列出正常、边界和失败输入，检查已有用户数据与旧客户端是否兼容。对照 Git 差异和测试结果，最后验收实际交付的包。

## 交给 AI 的维护要求

> 先阅读项目说明、依赖清单和启动入口，给出本功能从触发到显示的文件路径。把已确认的依据和待核实的推测分开。列出拟修改、只需查阅和需要重新生成的文件。说明哪些页面和数据可能受影响，提出最小改动及回归用例。实现后逐文件解释变化，列出实际运行的检查、未执行的检查及遗留风险。

## 需求到文件的常见映射

| 需求 | 先找 | 再核对 |
|---|---|---|
| 改一段文字 | 页面、组件、模板、翻译资源 | 是否被多页复用，测试是否断言旧字样 |
| 颜色或排版 | 局部样式、设计器文件、资源键 | 主题变量和全局选择器的影响 |
| 修改默认值 | 配置读取代码、默认配置、环境变量 | 线上覆盖与老用户已保存的偏好 |
| 修改金额或资格规则 | 服务、策略、纯计算模块 | 边界值、客户端重复计算、回归断言 |
| 增加显示字段 | 先确认实际响应中有没有 | 缺失时再查 DTO、查询、迁移，已有时只查前端适配和组件 |
| 修改表结构 | 模型、新迁移、旧数据默认值 | 读写双方、接口、导入导出和升级测试 |
| 打包后没有更新 | 构建目标、资源清单、产物版本 | 启动路径、缓存和真实成品，避免手改生成文件 |

## 框架与生态

### 前后端分离

一个仓库可有多个运行单元。Vue、React 负责浏览器界面，后端可以是 Python、Java 或 Node.js。

分别核对 web 和 server 的依赖、入口与启动命令。开发时看代理和端口，交付时确认静态资源与 API 如何部署。

从页面动作追回 API 字段，再查控制器、服务和数据源。若返回值正确，先缩小到前端取值与格式化，避免跨层重写。

### JavaScript 与 TypeScript 前端

React 常以 JSX 组件和钩子组合界面，Vue 常见单文件组件与组合函数，Next.js 可将页面渲染与接口路由放在同一工程。

先查 package.json 和锁文件确定工具链。Vite 常从 index.html 进入 main，Next.js 则按目录约定找 page、layout 和 route。

改一处页面时查页面自身和复用组件的参数。改所有页面的导航或主题时才看公共布局、全局样式和翻译资源。

### Node.js 服务

Node.js 是运行环境。Express 常通过中间件和 Router 注册处理器，NestJS 项目则常按 module、controller、service 组织。

看 scripts.start 到底指向源码、编译产物还是框架命令，再查路由挂载前缀。tsconfig 只说明 TypeScript 配置，不能证明前端框架。

查接口先拼出完整 URL，再定位输入校验、服务与返回契约。修改接口格式时也检查前端客户端和接口说明。

### Python Web

FastAPI 常用装饰器、请求模型和依赖声明。Django 把 URL、模型、模板、迁移放在项目及应用中。Flask 常借助应用工厂和蓝图拆分模块。

从 requirements 或 pyproject 确认实际依赖，找 uvicorn 的模块与对象、Django 的 settings 和 urls，或 Flask 工厂。虚拟环境是依赖副本。

先分清返回 JSON 还是渲染 HTML。字段在数据库里存在却没有显示时，沿序列化、模板上下文和客户端类型逐层核对。

### Python 桌面与工具

PySide、PyQt 连接 Qt 界面和 Python 回调。Tkinter 常用 mainloop。命令行项目也可能在 pyproject 的 scripts 注册入口。

看启动脚本是否进入 GUI 事件循环，再查按钮绑定、后台任务和打包规格。PyInstaller 的 dist 常为交付目录。

只改文案要先辨别设计器源、生成绑定和语言资源。源码运行正常而 EXE 异常时优先查资源清单、工作目录及重建记录。

### Java 服务端

JDK 提供运行和编译工具，Maven 或 Gradle 组织构建。Spring Boot 启动应用，MVC 处理请求，JPA 仓储或 MyBatis 映射完成数据访问。

找 pom.xml 或模块构建文件、主启动类、resources 配置及当前 profile。MyBatis 项目还可能把实际查询写在 mapper XML 中。

响应少字段时分清实体、查询映射、DTO 和序列化。改配置时检查环境覆盖。业务服务通常有单测，完整响应应有接口测试。

### Java 与 Android

Java 和 Kotlin 可以在同一应用共存。传统 Views 常使用 XML 布局，Compose 常以 Kotlin 函数描述界面。Room 负责结构化本地存储。

先看 Gradle 模块和 Manifest 的启动目标。沿 Activity 进入布局、ViewModel、仓储和 DAO。不要把 Kotlin 构建脚本数量当作业务占比。

改语言文案要找资源键和多个 values 目录。验证数据查询可用设备测试，验证纯输入规则通常可用本地 JVM 测试。

### C++ 原生库与 Qt

CMake 或 qmake 描述构建目标，Qt Widgets 通过信号和槽衔接界面，Qt Quick 常有 QML。vcpkg 或 Conan 也可能提供第三方依赖。

从实际构建的目标找到 main、库、include 和链接依赖。区分 .ui 源、.qrc 资源与 uic、moc 自动生成的文件。

改变对外方法签名要检查头文件、定义和所有调用者。只改内部算法时先看实现与单测，注意重新链接最终应用。

### C 程序与嵌入式

C 工程常把声明和实现分开，Make 或 CMake 整理编译与链接。固件可由硬件抽象层、板级支持、应用任务和启动汇编协作。

命令行程序从 main 和构建目标追踪。固件还要找复位入口、初始化和主循环，使用 FreeRTOS 时继续找任务创建和消息队列。

分清硬件读写、单位换算和输出格式。自有逻辑优先在主机做输入输出回归，实际外设行为再在相应硬件上确认。

### 多语言桌面外壳

桌面工程可能用 C# 与 WebView2、Electron 或其他外壳运行网页界面，计算和存储另由本地进程提供。

先确认窗口入口和实际加载的 HTML，再看消息、进程或 HTTP 通信边界，以及提供业务功能的模块。

在网页与桌面都复现时先看共享数据和 UI。只有一种宿主出现问题时，优先核对对应的加载路径、消息桥和资源打包方式。

## 01　订单管理台

示例目录　`order-desk/`

| 文件 | 职责 | 内容线索 |
|---|---|---|
| `README.md` | 启动说明。两条启动命令意味着两个运行单元。分别进入 web 和 server，看入口、依赖和端口如何对应。 | `前端 npm run dev · 后端 uvicorn app.main:app` |
| `web/package.json` | 前端依赖。Vite 负责开发与构建，vue 才是界面框架。改依赖时还需使用相应包管理器更新锁文件。 | `scripts.dev = vite · dependencies = vue, vue-router` |
| `web/package-lock.json` | 版本锁定。锁定 npm 实际解析的依赖树。排查环境差异时核对它，页面文案不在这里改。 | `node_modules/vue → 3.x` |
| `web/src/main.ts` | 前端入口。创建 Vue 应用，安装路由，把根组件挂到网页。要找某个页面，继续看路由表。 | `createApp(App).use(router).mount('#app')` |
| `web/src/router.ts` | 页面路由。把浏览器网址与页面组件关联。调整页面地址或新增导航入口时检查这里。 | `/orders → pages/Orders.vue` |
| `web/src/pages/Orders.vue` | 订单页。页面负责加载数据和组织筛选条件，表头与行内容交给共享表格。 | `listOrders() → rows → <OrderTable :rows="rows" />` |
| `web/src/components/OrderTable.vue` | 共享表格。控制每一行的展示和所有引用页面的列标题。更改标题无需换接口字段。 | `列「金额」 → row.total · 模板显示元` |
| `web/src/api/orders.ts` | 接口客户端。集中定义请求路径和前端响应类型，当前直接返回原始数组。页面不重新计算价格。 | `listOrders → GET /api/orders → { total: number }[]` |
| `web/src/styles/theme.css` | 全局样式。各页面共用的主题色。只改一个表头文案时不要改全局主题。 | `--brand: #08745e` |
| `server/requirements.txt` | 后端依赖。Python 包清单。服务器、Web 框架、数据访问和测试工具分工不同。 | `fastapi · uvicorn · sqlalchemy · pytest` |
| `server/app/main.py` | 后端入口。服务器导入这个 app。路由模块里的 /orders 和这里的 /api 合成完整接口路径。 | `app = FastAPI() · include_router(orders.router, prefix="/api")` |
| `server/app/routes/orders.py` | 接口路由。接收请求并原样返回服务结果。本例没有额外的响应字段白名单。 | `GET /orders → return list_orders()` |
| `server/app/services/orders.py` | 业务规则。查询已有单价、数量和优惠额，统一计算折后总价并组装返回字典。金额规则在这里维护。 | `total = price × qty − discount · 返回 {total}` |
| `server/app/repositories/orders.py` | 数据访问。把数据库记录交给服务层。现有查询已经提供优惠额，复用它无需迁移表结构。 | `SELECT price, qty, discount FROM orders` |
| `server/tests/test_orders.py` | 接口回归。已有接口测试。规则和返回字段变化时，更新断言并加边界样本。 | `原价 100，优惠 15 → total 85` |
| `web/dist/assets/index.js` | 构建产物。重新构建会覆盖这里的内容。即使搜到旧标题，也要回到源码组件修改。 | `打包后的压缩脚本` |

### 先判断

1. 根据依赖、入口和业务文件，这个项目最可能采用哪套技术？
2. 前端和后端分别从哪个源码文件创建应用？只选两个真正创建应用对象的文件。
3. 从页面发起请求到读取数据库，选出调用路径上的五个文件。排除启动配置和仅展示结果的组件。
4. 所有引用订单表格的页面都要把“金额”改为“实付金额”。字段名和计算方式保持不变。只选直接修改的源码。
5. 优惠超过原价时，实付最低为 0。接口格式不变。选出实现规则和补接口回归的文件。
6. 所有订单表格新增“优惠额”列。仓储已读 discount，路由和页面原样转发。选出新增返回字段、前端类型、列展示和后端断言需要修改的文件。

### 项目梳理

这是前后端分离的仓库。web 的依赖中有 vue，入口调用 createApp，单文件组件后缀为 .vue。server 的依赖和入口都指向 FastAPI。按运行单元判断主语言，不能用整个仓库里数量最多的后缀代替判断。

`web/src/pages/Orders.vue` → `web/src/api/orders.ts` → `server/app/routes/orders.py` → `server/app/services/orders.py` → `server/app/repositories/orders.py`

页面请求订单，客户端拼接接口路径，后端路由转给服务，服务再到仓储读数据。响应沿原路返回，页面把 rows 交给表格。前端页面路由与后端 API 路由是两套映射。

### 维护范围与验收

**找启动入口**　`web/src/main.ts`、`server/app/main.py`

先看 README 的两个启动命令，再核对创建应用的语句。依赖清单说明用什么，路由表说明往哪去。

**追踪数据**　`web/src/pages/Orders.vue`、`web/src/api/orders.ts`、`server/app/routes/orders.py`、`server/app/services/orders.py`、`server/app/repositories/orders.py`

顺着 listOrders、GET /api/orders、list_orders 和 SELECT 核对。若响应正确但列值为空，下一步才检查表格字段绑定。

**改表头**　`web/src/components/OrderTable.vue`

标题属于复用表格。打开两个引用页，确认标题同步变化、金额数值不变。改 dist 会在下次构建时丢失。

**修金额规则**　`server/app/services/orders.py`、`server/tests/test_orders.py`

在服务层处理下限，测试优惠等于和大于原价时都为 0，普通订单仍为 85。前端单独遮掉负数会让其他客户端继续收到错误值。

**跨层加字段**　`server/app/services/orders.py`、`web/src/api/orders.ts`、`web/src/components/OrderTable.vue`、`server/tests/test_orders.py`

先让服务返回 discount 并加断言，再对齐前端类型和表格。用 0 和 15 两笔订单核对显示，不必再建列或修改页面路由。

## 02　客服工单台

示例目录　`ticket-board/`

| 文件 | 职责 | 内容线索 |
|---|---|---|
| `package.json` | 依赖与脚本。scripts 说明 dev、build、test 各运行哪个工具。Vitest 执行测试，不是 UI 框架。 | `react · react-dom · vite · vitest` |
| `vite.config.ts` | 开发服务器。本地开发时转发 API，生产站点由部署环境处理。改它不一定影响线上。 | `server.proxy["/api"] → localhost:8000` |
| `tsconfig.json` | 类型检查。告诉 TypeScript 如何检查项目和解析别名。编译器接受的路径还要与构建工具一致。 | `strict: true · paths: @/* → src/*` |
| `index.html` | 网页外壳。浏览器载入这个文件，随后执行模块脚本。具体工单页面不写在这里。 | `#root · module /src/main.tsx` |
| `src/main.tsx` | 应用入口。挂载 React 根组件，后续页面由 App 选择。 | `createRoot(root).render(<App />)` |
| `src/App.tsx` | 页面路由。注册工单页地址。新增页面才需要考虑这里。 | `/tickets → TicketList` |
| `src/pages/TicketList.tsx` | 列表页。拥有页面标题和筛选控件，读取钩子返回的数据。每张卡片交给子组件。 | `useTickets(filter) → <TicketCard ticket={t} />` |
| `src/hooks/useTickets.ts` | 数据钩子。封装加载和失败状态，完整保留接口对象。共享请求状态问题从这里排查。 | `loadTickets(filter) → loading, error, data` |
| `src/api/tickets.ts` | 请求适配。定义响应类型，原样返回数组。本例服务端还传了 owner，前端类型没声明。 | `GET /api/tickets · Ticket = { subject, status }` |
| `src/components/TicketCard.tsx` | 工单卡片。所有卡片都从这里生成标题和状态，文案映射来自独立工具。 | `<h3>{ticket.subject}</h3> · label(ticket.status)` |
| `src/lib/status.ts` | 状态映射。纯展示规则。调整状态中文名时无需改后端枚举值。 | `open → 待处理 · closed → 已结束` |
| `src/components/TicketCard.module.css` | 组件样式。由卡片组件导入的 CSS 模块，影响本组件的局部外观。 | `.subject { font-size: 14px }` |
| `src/components/TicketCard.test.tsx` | 组件测试。验证组件渲染。新字段要加入测试输入及预期文字。 | `断言“待处理”并检查标题` |
| `mocks/tickets.json` | 开发样本。开发演示的假数据，生产接口不读取它。补演示字段要同步这里。 | `[{ subject: "退款", status: "open" }]` |

### 先判断

1. 根据依赖、入口和业务文件，这个项目最可能采用哪套技术？
2. 从 HTML 壳进入后，哪个文件把 React 根组件挂载到页面？
3. 工单一直转圈。选出列表页、管理 loading 的钩子和请求接口的三个文件。
4. 仅把工单卡片标题字号改为 16px，现有类名可用。
5. 将所有 open 展示为“待认领”，接口枚举不变。更新映射和已有组件断言。
6. 接口已返回 owner，页面和钩子透传对象。补全前端类型、卡片展示、开发样本和组件测试。

### 项目梳理

.tsx 可含 JSX，但不能单靠后缀推定框架。清单包含 react 和 react-dom，main.tsx 用 createRoot 挂载。Vite 配置说明开发与打包方式，未提供生产后端。

`src/App.tsx` → `src/pages/TicketList.tsx` → `src/hooks/useTickets.ts` → `src/api/tickets.ts`

路由选择页面，页面调用数据钩子，钩子访问请求模块。数据回来后页面把每张工单交给卡片，卡片再读取状态映射和样式。

### 维护范围与验收

**找挂载点**　`src/main.tsx`

入口脚本由 index.html 引用。页面路由由 App 注册，实际挂载调用在 main.tsx。

**查加载失败**　`src/pages/TicketList.tsx`、`src/hooks/useTickets.ts`、`src/api/tickets.ts`

顺序检查页面有没有发起加载、请求有没有结束、成功和失败路径是否都结束等待。样式无法修复状态。

**改局部样式**　`src/components/TicketCard.module.css`

核对该卡片和其他页面标题，确保只有使用这个 CSS 模块的标题受到影响。

**改状态文案**　`src/lib/status.ts`、`src/components/TicketCard.test.tsx`

改状态映射后用 open 与 closed 两个样本回归，组件结构和模拟数据里的枚举值不需要变。

**接入负责人**　`src/api/tickets.ts`、`src/components/TicketCard.tsx`、`mocks/tickets.json`、`src/components/TicketCard.test.tsx`

验证负责人有值、缺失时的占位文字。模拟数据不等于真实接口，两种来源都要核对。

## 03　内容发布站

示例目录　`story-hub/`

| 文件 | 职责 | 内容线索 |
|---|---|---|
| `package.json` | 依赖清单。框架会寻找约定目录，未必能看到项目手写的 main.tsx。 | `scripts.dev = next dev · next, react` |
| `next.config.mjs` | 框架配置。处理框架级别的图片配置和重定向，文章内容不在这里维护。 | `images · redirects` |
| `app/layout.tsx` | 公共布局。所有页面共同的外层布局。这里直接写了页脚版权文案。 | `<Header /> · {children} · <Footer />` |
| `app/page.tsx` | 首页入口。对应 /，由服务端页面直接调用数据模块，列表只展示已发布内容。 | `listPublished() → <StoryCard />` |
| `app/stories/[slug]/page.tsx` | 详情页面。方括号表示动态路径片段。/stories/spring 里的 spring 是文章标识。 | `slug → getStory(slug) → <Article />` |
| `app/api/stories/route.ts` | 接口入口。供外部客户端访问的 /api/stories。首页直接调数据函数，不经此 HTTP 接口。 | `GET → listPublished() → JSON` |
| `components/StoryCard.tsx` | 摘要组件。首页卡片的展示结构，正文由详情组件负责。 | `标题、摘要、详情链接` |
| `components/Article.tsx` | 正文组件。详情页传入完整文章，这里决定标题下面展示哪些内容。 | `article.title · article.content` |
| `lib/stories.ts` | 数据与筛选。读取完整记录，按状态筛选，两个函数均不裁剪字段。这里也定义 Story 类型。 | `listPublished、getStory · 读取 stories.json` |
| `data/stories.json` | 文章数据。这个教学站的真实内容来源，更新后按部署方式重新构建或发布。 | `{ slug, title, content, published }` |
| `tests/stories.test.ts` | 数据测试。验证草稿过滤、字段完整性和不存在的文章。 | `校验已发布列表和详情查询` |
| `.next/server/app/page.js` | 生成文件。由 Next.js 构建生成。重新构建会覆盖手工修改。 | `编译后的服务端页面` |

### 先判断

1. 根据依赖、入口和业务文件，这个项目最可能采用哪套技术？
2. 打开 /stories/spring 时，哪一个文件决定这条详情页面路由？
3. 只选首页入口、数据函数和实际数据文件。不要包含外部 API 或展示组件。
4. 所有页面页脚的版权文案同时更新，文字直接写在公共布局内。
5. 首页与外部列表接口都误展示草稿。选出共享筛选规则和回归测试。
6. 新增必填作者。修改真实内容、Story 类型、详情正文展示和字段完整性测试。详情页传完整对象，首页卡片不变。

### 项目梳理

next 依赖、next dev 和 app 目录的 page.tsx、layout.tsx、route.ts 一起指向 Next.js App Router。页面和服务端处理器可在同一个工程中。

`app/page.tsx` → `lib/stories.ts` → `data/stories.json`

首页在服务端直接读取公共数据函数，外部接口也复用它。浏览器没请求 /api/stories 不代表页面没读文章。先分清页面路线和 API 路线。

### 维护范围与验收

**找详情入口**　`app/stories/[slug]/page.tsx`

按目录对照 URL，动态部分由 [slug] 接收。route.ts 在这个工程里用于 JSON 接口。

**还原首页取数**　`app/page.tsx`、`lib/stories.ts`、`data/stories.json`

看首页直接调用的是 listPublished 还是 fetch。抓不到额外 HTTP 请求时别漏掉服务端读数据的路径。

**改全站页脚**　`app/layout.tsx`

打开首页和动态文章详情，确认两处都更新。不要逐页复制同一处文字。

**修草稿泄漏**　`lib/stories.ts`、`tests/stories.test.ts`

修复 listPublished 的判断，同时对比首页和 JSON 接口。删除草稿数据会掩盖问题。

**给详情加作者**　`data/stories.json`、`lib/stories.ts`、`components/Article.tsx`、`tests/stories.test.ts`

老文章都要补作者，再检查动态页显示和缺作者时测试能否失败。检查外部接口是否也会随完整记录新增字段。

## 04　库存接口服务

示例目录　`stock-api/`

| 文件 | 职责 | 内容线索 |
|---|---|---|
| `package.json` | 启动与依赖。确认启动脚本指向谁。pg 是 PostgreSQL 客户端，不能把整个工程认作 SQL 脚本。 | `start: node src/server.js · express, pg` |
| `.env.example` | 配置样例。供新环境复制参考。修改模板不会自动改变已部署环境的变量。 | `PORT=3000 · DATABASE_URL=示例` |
| `src/server.js` | 进程入口。负责真正监听。应用工厂和监听拆开后，测试可以直接复用 app。 | `app.listen(config.port)` |
| `src/config.js` | 配置解析。读取环境变量，在缺少配置时采用默认值。线上设置可以覆盖它。 | `process.env.PORT → 默认 3000` |
| `src/app.js` | 应用装配。挂载中间件与路由前缀。这个文件不调用 listen。 | `express() · app.use('/api', stockRoutes)` |
| `src/routes/stock.js` | 接口路由。和 /api 前缀组合成 /api/items。这里也登记兼容旧路径的别名。 | `GET /items → controller.list` |
| `src/controllers/stock.js` | 请求解析。负责接收参数和打包响应，将 min 传给业务函数。 | `读取 req.query.min · 返回 {items}` |
| `src/services/stock.js` | 筛选规则。统一定义库存阈值是否包含等号，读取来自仓储的完整记录。 | `repo.all() → 按 min 筛选` |
| `src/db/items.js` | 查询模块。数据库查询只返回已有两列。新增数据库字段时核对投影。 | `SELECT id, qty FROM items` |
| `migrations/001_init.sql` | 历史迁移。已应用到共享环境，作为结构历史保留。演进时新增迁移。 | `CREATE TABLE items (id, qty)` |
| `docs/openapi.yaml` | 接口契约。调用者按这份契约接入。路径、字段或输入语义变化要同步。 | `GET /api/items · 参数 min · 返回 id, qty` |
| `test/items.test.js` | 接口测试。测试直接加载 app，检查路径和响应。未启动真实生产监听。 | `请求 /api/items?min=1 · 校验边界` |

### 先判断

1. 根据依赖、入口和业务文件，这个项目最可能采用哪套技术？
2. 启动命令最终执行哪个源文件来监听端口？
3. 只选解析 min、应用规则、读取库存的三个文件。
4. 未传环境变量时默认改为 3100，配置样例也要同步。只改解析和示例。
5. 文档已经写明“至少 min 件”，实际等于 min 被排除。只改筛选规则和接口测试。
6. 保留旧路径，再把 /api/products 指向同一个列表处理器。更新路径挂载项、OpenAPI 和接口回归。

### 项目梳理

package.json 里的 start 启动 node，express 提供 HTTP 路由。没有组件目录也能是完整服务。Node.js 是运行环境，npm 管理包，两者不决定是否使用前端框架。

`src/app.js` → `src/routes/stock.js` → `src/controllers/stock.js` → `src/services/stock.js` → `src/db/items.js`

应用挂载统一前缀，路由把请求转给控制器。控制器转发参数，服务读取仓储结果后筛选。对外契约在 docs 里单独维护。

### 维护范围与验收

**找监听位置**　`src/server.js`

沿 package.json 的 start 找到 server.js，再追到 config.js 看端口来源。

**追阈值参数**　`src/controllers/stock.js`、`src/services/stock.js`、`src/db/items.js`

先看输入是否正确转成数字，再查比较规则，最后核对数据库实际读回的数量。

**改默认端口**　`src/config.js`、`.env.example`

用未指定端口和显式指定端口两种启动方式验证。监听代码只使用解析结果。

**修边界条件**　`src/services/stock.js`、`test/items.test.js`

测试数量比阈值小一、相等、大一的三条记录。契约已经正确，数据库查询没有阈值条件。

**增加兼容路径**　`src/routes/stock.js`、`docs/openapi.yaml`、`test/items.test.js`

只需在已有 /api 根前缀下加别名。两个地址应返回相同结果，不要复制业务层或改历史迁移。

## 05　课程报名站

示例目录　`classroom/`

| 文件 | 职责 | 内容线索 |
|---|---|---|
| `README.md` | 开发说明。这里给的是开发启动命令。生产入口还要看部署配置。 | `python manage.py runserver` |
| `requirements.txt` | 依赖。Django 提供 Web、模板和 ORM，数据库驱动是另一层。 | `Django · psycopg` |
| `manage.py` | 管理入口。运行管理命令，加载项目设置。日常页面文案不放在这里。 | `execute_from_command_line` |
| `config/settings.py` | 项目配置。判断启用哪些应用、根路由和数据库。具体连接值取自环境。 | `INSTALLED_APPS · ROOT_URLCONF · DATABASES` |
| `config/urls.py` | 根路由。把课程前缀交给独立应用，未在此处展开每一个页面。 | `courses/ → include(courses.urls)` |
| `courses/urls.py` | 应用路由。动态课程编号被送到详情视图。 | `<int:pk>/ → views.detail` |
| `courses/views.py` | 视图处理。读出完整课程对象传给模板，报名时调用 enrollment.can_join。 | `Course.objects.get(pk=pk) → render(detail.html, course)` |
| `courses/enrollment.py` | 报名规则。判断名额是否已满，供页面及提交路径复用。 | `can_join → seats > enrolled` |
| `courses/models.py` | 数据模型。字段和关系的定义处。新增持久化字段通常要同步迁移。 | `Course(title, seats, enrolled)` |
| `courses/templates/courses/detail.html` | 详情模板。服务端渲染页面内容，直接持有按钮文字和详情字段。 | `{{ course.title }} · 「立即报名」` |
| `courses/static/courses/detail.css` | 静态样式。模板引用的页面样式，不决定业务可否报名。 | `.enroll-button` |
| `courses/migrations/0001_initial.py` | 已执行迁移。旧环境上已有执行记录。不要只改历史脚本来更新现有库。 | `创建 Course 表` |
| `courses/migrations/0002_room.py` | 待新增迁移。本例预留的新文件位置。由模型变更生成，再审查老记录的默认值。 | `计划新增 · AddField room` |
| `courses/tests/test_detail.py` | 页面与规则测试。用测试客户端验证渲染和报名判断。 | `检查按钮、满员、详情字段` |

### 先判断

1. 根据依赖、入口和业务文件，这个项目最可能采用哪套技术？
2. 本地启动 runserver 的命令从哪个文件进入 Django？
3. /courses/7/ 是由哪两个文件共同匹配并把请求交给哪个视图文件的？
4. 仅把“立即报名”改成“提交报名”，已有页面用例断言旧文字。
5. 规定最多只开放 seats 减一的名额，空余一席给候补。已有字段够用，修改共用判断并更新测试。
6. 给课程永久保存 room，详情上展示，老数据默认“待定”。选模型、新迁移、模板、回归。

### 项目梳理

manage.py、settings.py、urlpatterns 和 Django 依赖共同说明这是 Django。每个业务应用可以带自己的模型、视图、模板和迁移，模板里的 HTML 不代表主要逻辑在 JavaScript。

`config/urls.py` → `courses/urls.py` → `courses/views.py` → `courses/models.py` → `courses/templates/courses/detail.html`

先匹配两级路由。视图通过模型拿到对象，再把它放入模板上下文。模型与模板没有直接互相调用，视图负责衔接。

### 维护范围与验收

**找管理入口**　`manage.py`

根据 README 找 manage.py。它负责命令行调度，实际页面由路由和视图接管。

**定位详情地址**　`config/urls.py`、`courses/urls.py`、`courses/views.py`

先消耗 courses/ 前缀，再匹配整数 7，最后调用 detail。模板负责产生 HTML。

**改按钮字样**　`courses/templates/courses/detail.html`、`courses/tests/test_detail.py`

改模板和断言。CSS 决定样式，视图没有拼接按钮文案。

**加名额限制**　`courses/enrollment.py`、`courses/tests/test_detail.py`

检查剩余 2、1、0 席时的结果，并确认页面与提交路径采用同一判断。

**新增教室字段**　`courses/models.py`、`courses/migrations/0002_room.py`、`courses/templates/courses/detail.html`、`courses/tests/test_detail.py`

视图传完整对象，无需再拼字段。检查新库和已有库两种迁移结果，再用历史课程验证“待定”。

## 06　小店日报

示例目录　`daily-report/`

| 文件 | 职责 | 内容线索 |
|---|---|---|
| `pyproject.toml` | 项目声明。Python 项目元数据与直接依赖。pandas 用于数据处理，不负责路由。 | `project.dependencies = flask, pandas` |
| `wsgi.py` | 部署入口。部署命令加载 wsgi:app。对象在工厂中装配。 | `app = create_app()` |
| `report/__init__.py` | 应用工厂。包初始化文件也能放工厂。本例在这里创建应用并登记各模块。 | `Flask(__name__) · register_blueprint(daily)` |
| `report/routes.py` | 请求处理。读取数据、组织日报，原样把 summary 放进模板。 | `/daily → summary(rows) → render_template` |
| `report/metrics.py` | 指标计算。汇总已读取的记录，把每日指标放入字典，模板按键使用。 | `summary → gross, order_count` |
| `report/source.py` | 读取模块。负责文件路径、列名和数据格式转换。 | `读取 data/orders.csv 的 price、status` |
| `data/orders.csv` | 业务数据。本例导入源。不要为修改统计规则而手动改历史订单。 | `price,status · 20,paid` |
| `report/templates/daily.html` | 页面模板。服务端模板，修改标题和增加指标展示都在此处。 | `今日销售 · {{ summary.gross }}` |
| `report/static/report.css` | 页面样式。日报数值的字体和颜色。由 HTML 模板引用。 | `.metric-value` |
| `tests/fixtures/orders.csv` | 测试输入。隔离的固定样本，不是日报生产数据。 | `两笔 paid` |
| `tests/test_daily.py` | 日报回归。计算或显示有变化时补样本和预期。 | `加载 fixtures 并检查金额` |

### 先判断

1. 根据依赖、入口和业务文件，这个项目最可能采用哪套技术？
2. 部署入口调用的 create_app 在哪里真正创建 Flask 并注册蓝图？
3. 源表把 price 改成 amount。定位真实输入、解析列名的模块和汇总函数，只选这三处供检查。
4. 所有日报数字改用更大的字体，只需调整已有样式。
5. 退款行应从销售额排除。选实现、补一行退款的测试样本和断言。
6. 原有两条测试记录够用，字典由路由透传。新增均价计算、模板显示、空单及正常订单断言。

### 项目梳理

pyproject.toml 列出 Flask，应用工厂注册 Blueprint，模板从 templates 加载。看见 .html 先判断它是静态页面还是服务端填充的模板。

`wsgi.py` → `report/__init__.py` → `report/routes.py` → `report/metrics.py` → `report/templates/daily.html`

启动时工厂登记日报路由。请求到来后读取 CSV，业务模块计算指标，模板负责格式化。测试提供另一份 CSV，互不覆盖。

### 维护范围与验收

**找应用创建点**　`report/__init__.py`

从 wsgi.py 继续追工厂。__init__.py 在这个项目中承担初始化职责。

**追查列名错误**　`data/orders.csv`、`report/source.py`、`report/metrics.py`

确认新列名如何转成业务层使用的字段。测试目录中的同名 CSV 不是这次导入的实际文件。

**调整数字外观**　`report/static/report.css`

在窄屏和长金额下检查排版。修改真实数据不会改变字体。

**修统计口径**　`report/metrics.py`、`tests/fixtures/orders.csv`、`tests/test_daily.py`

读取层已提供 status。做同金额的已付与退款两行，断言只累计已付，生产 CSV 原样保留。

**新增订单均价**　`report/metrics.py`、`report/templates/daily.html`、`tests/test_daily.py`

用销售额除以计入的订单数，先明确没有订单时的显示。测试可直接传空列表，无需修改原样本。

## 07　照片整理工具

示例目录　`album-desk/`

| 文件 | 职责 | 内容线索 |
|---|---|---|
| `pyproject.toml` | Python 依赖。Qt 的 Python 绑定负责窗口，Pillow 处理照片。依赖与业务文件分开。 | `PySide6 · Pillow · pytest` |
| `src/album/main.py` | 窗口入口。创建窗口后进入事件循环。真实按钮操作通常不在这里。 | `QApplication → MainWindow.show → app.exec` |
| `ui/main_window.ui` | 可编辑界面。设计器的源界面，按钮文字和布局在这里维护。重生成时保留原控件名。 | `QPushButton · objectName=sortButton · 文字“整理”` |
| `src/album/generated/ui_main.py` | 自动生成绑定。从 .ui 生成，窗口会导入它。本项目构建前自动重建且不提交生成文件。 | `Generated by pyside6-uic · setupUi` |
| `src/album/window.py` | 交互协调。绑定点击事件，收集参数，接收完成信号并展示结果。没有耗时算法。 | `sortButton.clicked → start_sort → SortJob` |
| `src/album/jobs/sort_job.py` | 后台任务。接收窗口传来的命名模板，处理文件并发回完成消息。 | `plan_names(files, pattern) → emit finished` |
| `src/album/naming.py` | 命名策略。确定文件名与冲突处理。可用假路径独立测试，不需要启动界面。 | `plan_names · 按拍摄日期命名` |
| `resources/defaults.json` | 默认设置。新用户默认值，已保存的个人偏好会覆盖它。 | `pattern = date · preview = true` |
| `resources/album.ico` | 应用图标。打包规格引用的资源，替换同路径图标通常不需改 Python。 | `多尺寸图标` |
| `album.spec` | 桌面打包。PyInstaller 构建输入。新增运行时资源要核对打包清单。 | `入口 main.py · datas 包含 defaults.json` |
| `tests/test_naming.py` | 命名测试。只验证命名策略，覆盖同名照片与缺少日期的情况。 | `两张同日照片的预期文件名` |
| `dist/album.exe` | 发布成品。重新构建后替换成品。改工作区源码不会让已经交付的 EXE 自动变化。 | `Windows 桌面程序` |

### 先判断

1. 根据依赖、入口和业务文件，这个项目最可能采用哪套技术？
2. 哪个文件启动 Qt 事件循环？
3. 从点击绑定到后台任务再到新文件名生成，选三个实现文件。
4. 按钮“整理”改为“按日期整理”。保留控件名。只选手工修改的源文件。
5. 相同文件名时追加递增编号，选策略和单元测试。
6. 新装默认关闭预览，同时把打包后丢失的默认配置资源补入清单。只修改默认值及构建输入。

### 项目梳理

.ui 是 Qt Designer 的界面描述，不能直接确定主语言。pyproject、QApplication 的 Python 导入和打包入口表明应用使用 PySide6。桌面框架由事件循环调度回调。

`src/album/main.py` → `src/album/window.py` → `src/album/jobs/sort_job.py` → `src/album/naming.py`

入口创建主窗口，按钮触发后台任务，任务调用命名模块，完成信号再返回窗口。界面布局和打包规格各自走一条构建路径。

### 维护范围与验收

**找运行入口**　`src/album/main.py`

先对照打包规格中的入口，再找 app.exec。看到 .ui 不能据此认定是 C++。

**按钮无响应**　`src/album/window.py`、`src/album/jobs/sort_job.py`、`src/album/naming.py`

对照控件名与信号，确认后台任务已经启动，再看命名函数是否给出预期结果。

**改按钮文字**　`ui/main_window.ui`

改设计器源文件，按工程流程重建绑定和成品，验证按钮仍有响应。手改 generated 会被覆盖。

**改同名处理**　`src/album/naming.py`、`tests/test_naming.py`

先用两张同日照片检验新名字，再验证没有重名时名字保持原样。无需调整窗口。

**捆绑默认设置**　`resources/defaults.json`、`album.spec`

检查 datas 的源路径和包内目标位置。重建后在没有旧偏好的环境启动，再确认旧用户的个人设置仍保留。

## 08　商品服务

示例目录　`catalog-service/`

| 文件 | 职责 | 内容线索 |
|---|---|---|
| `pom.xml` | 构建与依赖。声明 Java 依赖及插件。Maven 的标准主代码目录与测试目录分开。 | `spring-boot-starter-web · data-jpa · flyway` |
| `mvnw` | 构建入口脚本。帮助使用工程指定的 Maven 版本。不是业务服务启动类。 | `Maven Wrapper` |
| `src/main/java/shop/CatalogApplication.java` | 启动类。启动容器，在对应包范围内发现控制器、服务等组件。 | `@SpringBootApplication · SpringApplication.run` |
| `src/main/java/shop/controller/ItemController.java` | 对外接口。绑定路径参数，原样返回 ItemDto，不负责计算折扣。 | `GET /items/{id} → service.get(id)` |
| `src/main/java/shop/service/ItemService.java` | 业务层。应用规则，把查到的实体映射为响应对象。 | `repo.findById → 算售价 → new ItemDto` |
| `src/main/java/shop/repository/ItemRepository.java` | 仓储。按主键取完整实体，由框架生成常见查询实现。 | `extends JpaRepository<Item, Long>` |
| `src/main/java/shop/entity/Item.java` | 持久化实体。描述数据库字段，本例启用显式迁移管理表结构。 | `@Entity · price · name` |
| `src/main/java/shop/dto/ItemDto.java` | 响应类型。限定客户端能收到的字段，增加实体字段不自动进入 DTO。 | `record ItemDto(String name, int price)` |
| `src/main/resources/application.yml` | 基础配置。管理默认端口与环境选择，环境配置能覆盖基础值。 | `server.port: 8080 · spring.profiles` |
| `src/main/resources/application-dev.yml` | 开发环境配置。只在激活 dev 配置时使用。开发机端口调整优先检查这里。 | `server.port: 8081` |
| `src/main/resources/db/migration/V2__add_brand.sql` | 待新增迁移。Flyway 识别的新版本脚本。为已存在的商品设置兼容策略。 | `计划新增 · 商品表增加 brand 列` |
| `src/test/java/shop/ItemApiTest.java` | 接口回归。验证序列化结果和业务规则，用集成测试库运行。 | `GET /items/7 → 校验返回字段与售价` |
| `target/catalog.jar` | 打包产物。构建后运行的 JAR。修改源码后要重新构建并部署目标版本。 | `Maven package 输出` |

### 先判断

1. 根据依赖、入口和业务文件，这个项目最可能采用哪套技术？
2. 哪一个源文件启动应用容器？
3. 实体查到的数据正确。只选把实体转换成响应的服务、限定字段的类型。
4. 只把 dev 环境切到 8091，其他环境保持原样，端口没有外部覆盖。
5. 售价计算的舍入规则错了，字段和 SQL 不变。选规则与接口验证文件。
6. 数据库永久新增 brand，接口也要返回。选新迁移、实体、服务映射、DTO 和集成测试。

### 项目梳理

pom.xml 中的 Spring Boot starter、@SpringBootApplication 和控制器注解是强线索。Maven 组织依赖和构建，Spring 容器装配对象，JPA 管理实体与仓储。

`src/main/java/shop/controller/ItemController.java` → `src/main/java/shop/service/ItemService.java` → `src/main/java/shop/repository/ItemRepository.java` → `src/main/java/shop/entity/Item.java`

请求到控制器，服务通过仓储获得实体。服务再把实体变成 DTO，控制器把 DTO 交给框架序列化。多一列数据不代表响应会多一个字段。

### 维护范围与验收

**找启动类**　`src/main/java/shop/CatalogApplication.java`

找框架启动调用。mvnw 是构建工具的包装脚本，pom.xml 描述项目。

**响应缺字段**　`src/main/java/shop/service/ItemService.java`、`src/main/java/shop/dto/ItemDto.java`

从服务的 DTO 构造参数和响应类型同时检查；本例控制器没有二次裁剪。

**单改开发端口**　`src/main/resources/application-dev.yml`

核对启动日志中的活动环境和监听端口，再用默认环境复核 8080。

**修折扣**　`src/main/java/shop/service/ItemService.java`、`src/test/java/shop/ItemApiTest.java`

在业务层统一修正，用会产生小数的价格和无需舍入的价格回归。

**增加品牌**　`src/main/resources/db/migration/V2__add_brand.sql`、`src/main/java/shop/entity/Item.java`、`src/main/java/shop/service/ItemService.java`、`src/main/java/shop/dto/ItemDto.java`、`src/test/java/shop/ItemApiTest.java`

仓储查完整实体，控制器直接返回 DTO。迁移先兼容旧数据，再核对品牌从实体到 JSON 的每一步。

## 09　随手记客户端

示例目录　`pocket-notes/`

| 文件 | 职责 | 内容线索 |
|---|---|---|
| `settings.gradle.kts` | 模块清单。先定位应用模块，多模块工程还要检查依赖的库模块。 | `include(":app")` |
| `app/build.gradle.kts` | 模块构建。声明 SDK 配置、应用依赖和构建类型。Room 负责本地持久化。 | `com.android.application · appcompat · room` |
| `app/src/main/AndroidManifest.xml` | 应用声明。声明从桌面启动时进入哪个 Activity，还可包含其他组件及权限声明。 | `NoteActivity · MAIN · LAUNCHER` |
| `app/src/main/java/notes/NoteActivity.java` | 页面入口。加载布局，连接按钮与界面状态。点击事件从这里进入。 | `setContentView(activity_note) · save → viewModel.save` |
| `app/src/main/java/notes/NoteViewModel.java` | 界面状态。校验输入并维护保存状态，不直接操作屏幕控件。 | `trim title · repo.save(note)` |
| `app/src/main/java/notes/NoteRepository.java` | 数据协调。将上层保存请求交给本地 DAO，隔离具体存储。 | `save → dao.insert` |
| `app/src/main/java/notes/NoteDao.java` | 本地查询。决定记录怎样写入和排序。已有 updated 字段。 | `Room · INSERT · ORDER BY updated DESC` |
| `app/src/main/res/layout/activity_note.xml` | 页面布局。控件排列和资源引用。文案实际由字符串资源提供。 | `Button id/save · text=@string/save_note` |
| `app/src/main/res/values/strings.xml` | 默认文案。默认语言环境下的按钮文本，资源键由布局引用。 | `save_note = Save` |
| `app/src/main/res/values-zh/strings.xml` | 中文文案。中文环境的本地化资源，保持与默认文案相同的键。 | `save_note = 保存` |
| `app/src/test/java/notes/NoteViewModelTest.java` | 本地单元测试。在本地 JVM 验证输入规则，无需启动完整界面。 | `校验空标题和正常标题` |
| `app/src/androidTest/java/notes/NoteDaoTest.java` | 设备数据库测试。在设备或模拟器上验证真实查询行为。 | `用 Room 测试库验证写入与排序` |
| `app/build/outputs/app.apk` | 安装包。修改后重新构建，检查安装的是新包。应用数据不存放在这里。 | `Gradle 构建输出` |

### 先判断

1. 根据依赖、入口和业务文件，这个项目最可能采用哪套技术？
2. 选出声明桌面启动目标和加载页面布局的两个文件。
3. 从点击“保存”到数据库插入，选出依次处理的四个 Java 文件。
4. 仅中文环境把“保存”改为“保存笔记”，默认英文文案不变。
5. 仅含空格的标题不能保存。选负责校验的实现和本地 JVM 测试。
6. 按更新时间从旧到新排列，数据库已有字段。选排序查询和设备数据库测试。

### 项目梳理

Gradle 的 .kts 是构建脚本语言。业务源是 .java，Android 应用插件、Manifest、Activity 和 XML 布局共同说明这是 Java Android Views 项目。不要因看到 .kts 就认定主语言是 Kotlin。

`app/src/main/AndroidManifest.xml` → `app/src/main/java/notes/NoteActivity.java` → `app/src/main/java/notes/NoteViewModel.java` → `app/src/main/java/notes/NoteRepository.java` → `app/src/main/java/notes/NoteDao.java`

从桌面启动时先由 Manifest 指向 Activity。保存按钮调用 ViewModel，仓储把数据送给 Room DAO。布局和多语言文案通过资源编号协作。

### 维护范围与验收

**确认启动页面**　`app/src/main/AndroidManifest.xml`、`app/src/main/java/notes/NoteActivity.java`

对照 MAIN、LAUNCHER 和目标类。Gradle 决定怎么构建，不直接指定按钮事件。

**追保存过程**　`app/src/main/java/notes/NoteActivity.java`、`app/src/main/java/notes/NoteViewModel.java`、`app/src/main/java/notes/NoteRepository.java`、`app/src/main/java/notes/NoteDao.java`

用界面、状态、仓储、数据库四个边界判断请求在哪里中断。

**改中文文案**　`app/src/main/res/values-zh/strings.xml`

查布局绑定的资源键，再改 values-zh 下对应值。测试两个语言环境。

**禁止空白标题**　`app/src/main/java/notes/NoteViewModel.java`、`app/src/test/java/notes/NoteViewModelTest.java`

用空串、全空格和正常标题测试，失败时不应调用仓储。

**更改列表顺序**　`app/src/main/java/notes/NoteDao.java`、`app/src/androidTest/java/notes/NoteDaoTest.java`

构造两笔时间不同的记录，检查第一条的更新时间。排序不归按钮布局或 ViewModel 输入测试负责。

## 10　视频导出助手

示例目录　`clip-desk/`

| 文件 | 职责 | 内容线索 |
|---|---|---|
| `CMakeLists.txt` | 构建目标。登记 .cpp、.ui 和 .qrc，开启自动处理。添加新实现文件时确认它属于正确的构建目标。 | `find_package(Qt6 Widgets) · AUTOUIC · add_executable` |
| `src/main.cpp` | 启动入口。初始化窗口和事件循环。导出任务要继续跟进主窗口信号。 | `QApplication → MainWindow.show → app.exec` |
| `include/MainWindow.h` | 窗口声明。声明窗口成员和槽函数。仅改现有函数内部实现通常无须改头文件。 | `class MainWindow · void onExport()` |
| `src/MainWindow.cpp` | 交互实现。按钮触发后读取参数，调用导出服务，显示完成状态。 | `connect(exportBtn, clicked, onExport) · exporter.run(path)` |
| `forms/MainWindow.ui` | 界面源文件。按钮的文字和布局由设计器维护。保留对象名可避免破坏已有信号绑定。 | `exportBtn · “开始导出”` |
| `include/Exporter.h` | 服务接口。对调用者公开导出参数及返回值，签名变化要对照实现与调用者。 | `Result run(Path path)` |
| `src/Exporter.cpp` | 服务实现。执行实际导出。固定质量定义在实现中，现有签名只传路径。 | `run(path) → open encoder · 默认质量 80` |
| `resources/assets.qrc` | 资源索引。把文件打进程序资源，源码引用别名。换路径需要同步索引。 | `alias logo → images/logo.png` |
| `resources/images/logo.png` | 图标素材。资源索引已经使用这个路径，换同名图片后重新构建。 | `启动页标志` |
| `tests/ExporterTest.cpp` | 服务测试。验证服务行为。必填参数变化时旧测试也必须更新调用方式。 | `调用 run(path) · 比较质量和输出路径` |
| `build/ui_MainWindow.h` | 生成头文件。从设计器源文件重建，不能把这里只改一次当成长期修复。 | `由 uic 从 MainWindow.ui 生成` |

### 先判断

1. 根据依赖、入口和业务文件，这个项目最可能采用哪套技术？
2. 从哪个源文件进入 GUI 事件循环？
3. 从按钮点击到编码器，选出两个包含实际调用逻辑的 .cpp 文件，不选声明与入口。
4. 把“开始导出”换成“生成视频”，控件名不变。只选人工编辑的源文件。
5. 默认值从 80 改为 85，不改函数签名。更新实现和服务测试。
6. 把质量变成 run 的第二个必填参数。窗口已有质量选择器。选服务声明、定义、实际调用点和测试。

### 项目梳理

CMake 目标连接 Qt6::Widgets，main.cpp 创建 QApplication。.ui 是设计器输入，.qrc 是资源清单。C++ 的声明与实现常分文件，改接口要对照调用点。

`src/main.cpp` → `src/MainWindow.cpp` → `src/Exporter.cpp`

入口创建窗口，窗口通过信号进入 onExport，再调用导出实现。编译时头文件提供声明，设计器与资源工具生成必要的构建输入。

### 维护范围与验收

**找入口**　`src/main.cpp`

查看 CMake 构建目标并找到 QApplication 和 app.exec。构建脚本本身不负责收按钮事件。

**跟踪导出**　`src/MainWindow.cpp`、`src/Exporter.cpp`

先搜 connect 和 onExport，再看 Exporter::run 的实现。头文件只能说明接口。

**改按钮标题**　`forms/MainWindow.ui`

界面布局交给 .ui，生成头文件随构建更新。重建后验证点击仍触发原来的槽。

**调默认质量**　`src/Exporter.cpp`、`tests/ExporterTest.cpp`

只改内部默认值。现有参数、调用点和声明不变，测试应核对新值。

**暴露新参数**　`include/Exporter.h`、`src/Exporter.cpp`、`src/MainWindow.cpp`、`tests/ExporterTest.cpp`

索引所有 run 调用。传入 60 与 90 查看是否分别生效，再做完整构建，不能只改 .h。

## 11　图像转换工具

示例目录　`frame-kit/`

| 文件 | 职责 | 内容线索 |
|---|---|---|
| `README.md` | 使用约定。公开的命令行示例。参数名字变化时同步面向用户的说明。 | `frame-cli image.png --width 320` |
| `CMakeLists.txt` | 总构建脚本。把各子工程加入构建，细节由子目录的脚本维护。 | `add_subdirectory(lib) · add_subdirectory(cli) · tests` |
| `lib/CMakeLists.txt` | 库目标。显式列出库源文件。新增实现文件要加入这个列表。 | `add_library(frame src/resize.cpp)` |
| `lib/include/frame/resize.hpp` | 公开声明。库对外的调用约定。变更签名时要检查所有调用者。 | `Image resize(Image, Size)` |
| `lib/src/resize.cpp` | 缩放实现。决定缩放结果。命令行和其他调用者共享这个逻辑。 | `resize → 限制最小宽度` |
| `cli/CMakeLists.txt` | 工具目标。工具依赖库，目标名与源码名不同。定位 CLI 入口时先看目标。 | `add_executable(frame-cli main.cpp) · link frame` |
| `cli/main.cpp` | 命令行入口。读取参数并调用库，对使用者显示帮助文案。 | `parse --width → resize(image, size) → write` |
| `tests/data/tiny.png` | 测试样本。测试使用的输入，不是程序图标或客户图片。 | `宽度 8 像素的小图` |
| `tests/resize_test.cpp` | 库单元测试。直接调用公开接口，核对边界结果。 | `GoogleTest · 检查最小宽度` |
| `tests/cli_test.py` | 命令行验收。用 Python 验收成品行为。它不能代表工具本身是 Python 写的。 | `启动 frame-cli 并比对 --help` |
| `build/libframe.a` | 静态库产物。库变更后需重建并重新链接工具。不要把产物当实现来编辑。 | `归档的已编译对象` |

### 先判断

1. 根据依赖、入口和业务文件，这个项目最可能采用哪套技术？
2. 选出定义 frame-cli 这个构建目标及其真正 main 函数的两个文件。
3. 想确认库的缩放结果和命令行帮助文案，分别看哪两个测试源文件？
4. 只改 --help 的显示句子，并更新断言该句子的测试。README 示例命令不变。
5. 所有调用者都应使用新下限，签名保持不变。选实现和库单测。
6. 公开选项从 --width 改成 --size，库 API 不变。找解析器、用户示例和 CLI 验收脚本。

### 项目梳理

一个仓库产出两个目标。CMake 的 add_library 与 add_executable 区分库和工具，.hpp、.cpp 与 C++ 标准设置指向主体语言。测试框架单独链接。

`cli/main.cpp` → `lib/include/frame/resize.hpp` → `lib/src/resize.cpp`

工具依据公开头文件中的声明调用库，链接时连到真正实现。运行时没有“执行头文件”这一步。测试还可以从库或 CLI 两种边界进入。

### 维护范围与验收

**定位可执行程序**　`cli/CMakeLists.txt`、`cli/main.cpp`

顶层脚本把子工程引入，cli/CMakeLists.txt 才声明这个可执行目标和入口文件。

**判断两类测试**　`tests/resize_test.cpp`、`tests/cli_test.py`

一个跨过命令行直接调用库，一个启动已经构建的工具。图片只是输入样本。

**改帮助文案**　`cli/main.cpp`、`tests/cli_test.py`

界面文字和成品验收一起更新，库代码不需知道命令行帮助。

**修最小宽度**　`lib/src/resize.cpp`、`tests/resize_test.cpp`

调整库内部规则并让测试覆盖小于、等于和大于下限的情况。只修 CLI 会遗漏其他调用方。

**改参数名称**　`cli/main.cpp`、`README.md`、`tests/cli_test.py`

同步使用说明与实际参数，明确旧参数是否兼容，跑命令行验收。不要把用户参数变化扩展成 C++ 库签名变化。

## 12　温度显示器

示例目录　`meter-fw/`

| 文件 | 职责 | 内容线索 |
|---|---|---|
| `README.md` | 硬件说明。确认目标板与工具链。先定位可修改的应用层和再生成规则。 | `STM32 · 温度单位 °C · 串口输出` |
| `meter.ioc` | 生成配置。图形化配置的源信息，生成初始化代码。重新生成时注意用户代码保留区域。 | `I2C1 · USART2 · 引脚映射` |
| `startup/startup.s` | 启动汇编。芯片复位开始的位置之一。转入 C 入口前的初始化通常在这里完成。 | `Reset_Handler → SystemInit → main` |
| `board.ld` | 链接脚本。给链接器描述内存区域和段布局。普通单位换算不在这里改。 | `FLASH · RAM · sections` |
| `Core/Src/main.c` | C 主入口。生成的初始化与用户入口共存，调用自有业务循环。手工扩展应遵循生成器保留区约定。 | `HAL_Init → init → while → app_tick()` |
| `Core/Inc/main.h` | 板级声明。供实现引用的硬件名称。与应用中的显示格式分开。 | `引脚名和外设声明` |
| `Drivers/STM32_HAL/i2c.c` | 厂商驱动。提供总线读写能力，直接改供应商实现升级时容易丢失。本例业务不需要改驱动。 | `HAL_I2C_Mem_Read` |
| `App/app.c` | 业务调度。串联采样、换算和显示，决定调用顺序和周期。 | `read_raw → to_celsius → format_temp` |
| `App/sensor.c` | 传感器适配。封装读取、字节拼接和状态码。目标硬件更换时先核对协议。 | `read_raw → HAL_I2C_Mem_Read` |
| `App/temperature.c` | 换算模块。只做数值换算，可在开发机上独立验证。 | `to_celsius(raw) → 温度数值` |
| `App/display.c` | 输出格式。负责小数位与文字，数值本身由换算模块提供。 | `format_temp → 一位小数 + °C` |
| `tests/test_temperature.c` | 主机测试。用固定原始值验证换算和显示，不要求每次都连接开发板。 | `检查零点、负值和格式化文本` |
| `build/meter.bin` | 固件产物。刷新固件前确认工具链和目标板。源代码改动需要重新构建。 | `编译链接后导出的二进制` |

### 先判断

1. 根据依赖、入口和业务文件，这个项目最可能采用哪套技术？
2. 按复位到 C 主循环的顺序找出两个入口文件。
3. 仅从自有业务调度向下追到总线读取，选调度、传感器适配和厂商实现。
4. 数值不变，显示保留两位小数并更新已有文本断言。
5. 产品统一校准换算比例。采样正常，显示规则不变，选纯计算模块和单测。
6. 在自有调度中切换单位，补华氏换算与单位标志，并在主机上回归。不改现有对外接口和硬件采样。

### 项目梳理

.ioc、Core、Drivers 和链接脚本提示这是微控制器项目。主循环和模块实现是 C，少量 .s 是启动汇编。区分芯片厂商代码、生成代码与自有业务模块。

`startup/startup.s` → `Core/Src/main.c` → `App/app.c` → `App/sensor.c` → `Drivers/STM32_HAL/i2c.c`

复位后进入 C 主循环，再进入应用调度，采样适配器调用驱动。原始数据随后回到应用层，经过换算和显示。图中同时包含启动和请求方向。

### 维护范围与验收

**区分两种入口**　`startup/startup.s`、`Core/Src/main.c`

启动汇编与 C 主入口负责不同阶段。链接脚本决定布局，并不执行应用循环。

**追采样路径**　`App/app.c`、`App/sensor.c`、`Drivers/STM32_HAL/i2c.c`

用这三处定位读数来源。为理解而查看厂商代码，不代表需要编辑它。

**改显示精度**　`App/display.c`、`tests/test_temperature.c`

用相同原始值对照输出文本。不要为了多显示一位就改变传感器换算系数。

**修正换算系数**　`App/temperature.c`、`tests/test_temperature.c`

对照给定标定点验证零点、正负温度。无需修改外设配置与供应商驱动。

**新增单位选择**　`App/app.c`、`App/temperature.c`、`App/display.c`、`tests/test_temperature.c`

核对选择路径和实际显示，0°C 应对应 32°F。让 AI 解释是否二次换算，生成入口和驱动保持不动。

## 13　天气命令行

示例目录　`weather-cli/`

| 文件 | 职责 | 内容线索 |
|---|---|---|
| `README.md` | 使用说明。描述选项和输出格式。面向用户的约定改变时要更新。 | `weather --city Shanghai` |
| `Makefile` | 构建规则。定义源文件如何编译和链接。先看实际目标再判断哪些目录参与构建。 | `CC=cc · src/main.c src/http.c src/parse.c src/output.c · -lcurl` |
| `src/main.c` | 命令入口。读 --city，选择城市，协调各步骤和退出状态码。 | `parse_args → fetch → parse → print_weather` |
| `include/weather.h` | 共享声明。多个 .c 共享的结构体和函数声明。新增跨模块字段从这里核对。 | `struct Weather { double temperature; }` |
| `src/http.c` | 网络适配。决定请求参数和超时，不负责解释接口字段。 | `libcurl · GET /forecast?city=…` |
| `src/parse.c` | 响应解析。把外部数据转换成共享结构体。接口改字段时优先检查映射。 | `cJSON · temperature → Weather.temperature` |
| `src/output.c` | 终端输出。控制文本标签、顺序和精度。界面在这个工程里是终端。 | `printf · temperature` |
| `tests/fixtures/forecast.json` | 响应样本。供测试使用的接口快照。接口字段变更时要更新。 | `{ "temperature": 22 }` |
| `tests/test_parse.c` | 解析测试。纯本地测试，用来发现字段缺失和格式不符。 | `对照快照验证温度` |
| `third_party/cJSON.c` | 第三方源码。提供通用能力。天气字段名应该放在业务适配层。 | `JSON 解析库` |
| `build/parse.o` | 目标文件。由编译器生成，链接阶段再使用。需要调整解析时回到 .c 文件。 | `编译输出` |

### 先判断

1. 根据依赖、入口和业务文件，这个项目最可能采用哪套技术？
2. 接收 --city 参数的源文件在哪里？
3. 只选请求天气、转换 JSON、输出温度的三个业务模块。
4. 温度单位从 C 显示为 °C。仅修改输出模块，不改变文档示例命令和数值。
5. 外部响应把 temperature 改成 temp，内部字段名保持不变。选映射、样本和解析断言。
6. 现有响应已有 humidity。选共享结构、解析、显示、测试样本与解析测试。网络请求不变。

### 项目梳理

Makefile 用 C 编译器编译 .c 并链接 libcurl，主入口读取命令行参数。libcurl 是网络库，cJSON 处理返回的 JSON。没有页面目录也能是完整应用。

`src/main.c` → `src/http.c` → `src/parse.c` → `src/output.c`

main 依次调用网络、解析和输出函数。解析和输出通过头文件中定义的 Weather 交换值；这是数据流顺序，不要求网络模块自己调用解析器。

### 维护范围与验收

**找入口**　`src/main.c`

先看 README 示例，再跟到带命令行参数的 main。Makefile 只负责编译。

**追温度来源**　`src/http.c`、`src/parse.c`、`src/output.c`

将网络原文、结构体里的数值与最终文本逐层比较，避免把显示问题错归给解析库。

**改单位标签**　`src/output.c`

在目标终端核对字符显示和数值。解析器仍输出相同的数据。

**接口键改名**　`src/parse.c`、`tests/fixtures/forecast.json`、`tests/test_parse.c`

用新版响应快照验证适配，补缺字段回归。业务结构与输出继续读原来的内部名字。

**新增湿度**　`include/weather.h`、`src/parse.c`、`src/output.c`、`tests/fixtures/forecast.json`、`tests/test_parse.c`

补上每个数据边界，重新构建引用头文件的模块。无需改第三方解析库和已有构建目标清单。

## 14　代码研习室自身

示例目录　`code-lab/`

| 文件 | 职责 | 内容线索 |
|---|---|---|
| `桌面版说明.md` | 使用与构建说明。读构建要求、桌面数据目录和自检方式。app 子目录也能单独作为网页版启动。 | `python -B -X utf8 build.py` |
| `Program.cs` | 桌面窗口入口。创建原生窗口并启动 worker，加载打包页面，处理导出等原生请求。 | `Main → LabWindow → WebView2` |
| `bridge.js` | 桌面通信。构建时替换网页版 fetch 的调用实现。网页版正常而桌面异常时比较两套通信路径。 | `postNative → WebView2 message` |
| `worker.py` | 桌面判题入口。通过本地输入输出传递请求，复用网页版的判题和课程数据。 | `/catalog → engine.catalog()` |
| `build.py` | 构建清单。收集资源，组合桌面通信脚本并打包。新增独立前端文件时要核对是否被收录。 | `runtime() · interface() · 编译 EXE` |
| `app/lab.py` | 网页版入口。启动本机服务，只提供允许的页面资源。桌面版启动不需要这个 HTTP 端口。 | `HTTPServer · /catalog · 静态文件白名单` |
| `app/engine.py` | 课程汇总与判题。提供 SQL 判题和课程目录，两个宿主复用。 | `catalog → library · evaluate` |
| `app/reading.py` | 课程读取器。将课程源材料组织成前端接收的数据结构。只改现有讲解通常无须改解析器。 | `library → 读码课、项目和文件词典` |
| `app/reading/projects.txt` | 项目教材。项目维护主课的内容来源。需要改某道题的解释时先按项目和题名找到记录。 | `每个案例包含路径、职责、调用过程和维护题` |
| `app/web/index.html` | 共享页面外壳。网页和桌面共用。引入额外脚本时核对两端资源路径。 | `样式引用、脚本和主容器` |
| `app/web/projects.js` | 项目练习交互。浏览项目、显示职责和判断答案的前端模块，独立于 SQL 判题。 | `目录点击、文件选择与判定` |
| `app/web/projects.css` | 项目页面外观。调整这一课的局部间距和布局，不影响 SQL 编辑器。 | `项目目录、文件卡和任务布局` |
| `app/tests/test_projects.py` | 内容检查。检验教材中引用的路径、答案和说明是否存在。界面交互另有桌面自检。 | `检查项目编号、路径和引用完整性` |
| `release/代码研习室.exe` | 最终成品。需要重新构建与运行自检。给旧程序同目录放一个新 JS 文件不会改变内嵌资源。 | `桌面构建输出` |

### 先判断

1. 根据依赖、入口和业务文件，这个项目最可能采用哪套技术？
2. 想分别调试网页版和 Windows 原生窗口，先找哪两个宿主入口文件？
3. 网页能读到课程，桌面无响应。只选发出原生消息的脚本、接收转发消息的窗口、后台接收请求的模块。
4. 某项目的一行文件职责说明写错字了。只选直接编辑的课程源文件，之后重新导出讲义并打包。
5. 目录文件行的留白太小。现有 DOM 结构满足需要，只选调整间距的文件。
6. 假设同事已写好独立的提示脚本。只选现有工程中需要登记的页面引用、网页资源白名单和桌面构建清单。

### 项目梳理

同一套页面有两种宿主。网页版由 Python HTTP 服务提供资源，桌面版由 C# 加载 WebView2 并通过消息联系 Python worker。没有 package.json 也能有交互界面。

`Program.cs` → `bridge.js` → `worker.py` → `app/engine.py` → `app/reading.py` → `app/reading/projects.txt`

桌面窗口装入页面，JS 通过桥发起目录请求，worker 调用引擎和教材读取器。网页版从 lab.py 进入同一引擎。最后由 projects.js 把数据呈现为文件树。

### 维护范围与验收

**找两种入口**　`app/lab.py`、`Program.cs`

网页版从 lab.py 启动，桌面入口在 Program.cs。worker 是桌面后台进程，build.py 在构建阶段运行。

**只查桌面通信**　`bridge.js`、`Program.cs`、`worker.py`

顺着请求编号核对三处收发，随后再到共享 engine。发生于桌面端的故障不宜先改网页路由。

**修教材错字**　`app/reading/projects.txt`

按文件路径与说明定位原始内容。生成讲义和内嵌资源要从同一来源更新。

**改目录外观**　`app/web/projects.css`

修改项目专用样式，在长路径和小窗口下复核。打包后检查桌面版是否同步变化。

**接入额外脚本**　`app/web/index.html`、`app/lab.py`、`build.py`

确认网页能请求新文件、桌面包确实包含它，且页面在使用前加载脚本。不要把新文件粘在 release 目录里。

## 目录速查

| 常见名称 | 用途 | 核对方法 |
|---|---|---|
| `src`、`source` | 应用源码 | 先找主入口和模块，再按功能追踪。Maven 的 src/main 和 src/test 分别承载生产代码和测试。 |
| `app`、`application` | 应用模块 | 可能是应用根目录、Android 模块或 Next.js 路由目录。结合相邻清单、启动方式判断。 |
| `web`、`frontend`、`client` | 前端工程 | 优先看 package.json、入口脚本与页面目录。也可能只是后端提供的静态文件。 |
| `server`、`backend` | 后端工程 | 优先看启动脚本、接口注册、服务和依赖清单。和前端目录可以有不同语言。 |
| `pages`、`views`、`screens` | 页面或视图 | 从 URL 或菜单定位完整页面，跟进页面引用的组件。Django 的视图也可能是处理请求的 Python 函数。 |
| `components`、`widgets` | 可复用组件 | 表格、按钮、弹窗常在这里。先列出引用它的页面，只改一页时考虑页面参数。 |
| `layouts`、`layout` | 公共布局 | 常定义导航和页脚。Android 的 res/layout 通常是单个界面的 XML 文件。 |
| `router`、`routes` | 路由映射 | 从页面地址或 HTTP 方法和路径找到实际处理器，留意统一前缀和嵌套路由。 |
| `api`、`clients` | 接口适配 | 在前端通常封装网络请求，在服务端可能注册接口。先看调用方向，再决定改请求还是响应。 |
| `controllers`、`handlers`、`controller` | 请求处理 | 解析请求、调用服务、组织响应。新增输入或错误响应时常需要调整。 |
| `services`、`service` | 业务逻辑 | 优惠、报表、校验等规则可能集中在这里。看看还有哪些入口会调用同一个服务。 |
| `repositories`、`repository`、`dao` | 数据访问 | 封装增删改查。遇到漏字段、重复结果或排序问题，核对查询语句及映射。 |
| `models`、`entity`、`entities` | 数据模型 | 可能对应数据库表，也可能存放业务对象。查使用的 ORM、迁移和序列化设置。 |
| `dto`、`schemas`、`serializers` | 接口字段定义 | 约束参数、输出和校验。数据库中已有字段不代表客户端能收到它。 |
| `state`、`stores`、`store` | 共享状态 | 关注状态来源、更新、缓存和界面刷新。不要把临时界面状态当作持久数据。 |
| `hooks`、`composables` | 界面复用逻辑 | React 自定义钩子、Vue 组合函数常处理拉取数据、等待和错误状态。 |
| `templates` | 渲染模板 | 从服务端 render 调用找模板和传入字段。文字可能来自模板或翻译资源。 |
| `static`、`public` | 公开静态资源 | 查图片、图标和原样复制的文件。核对构建配置与访问路径，不放私密配置。 |
| `assets`、`images`、`icons` | 资源文件 | 图片、字体、图标可能参与打包。更名还需修改引用或资源索引。 |
| `styles`、`css`、`theme` | 样式与主题 | 全局变量可能影响大量页面。先定位选择器和生效范围。 |
| `locales`、`i18n`、`values`、`values-zh` | 本地化文案 | 用翻译键或 Android 资源名定位每种语言的文字，别破坏占位符。 |
| `config`、`settings` | 配置 | 查默认值、开发和生产差异，以及启动时是否被环境变量覆盖。 |
| `data`、`db` | 数据与脚本 | 区分种子、真实数据、数据库文件、查询和生成结果。先确认谁读写，避免误改客户数据。 |
| `migration`、`migrations` | 数据库结构演进 | 已应用的变更通常保留，再新增后续版本。检查旧数据、默认值和升级方式。 |
| `tests`、`test`、`__tests__` | 自动化测试 | 从用例命名和断言确认预期。新增规则时补正常、边界和失败例子。 |
| `fixtures`、`mocks`、`__mocks__` | 测试与模拟输入 | 确认加载它的是测试、演示还是真实服务。只改模拟数据可能只让演示看起来正常。 |
| `e2e`、`androidTest` | 集成验证 | 通过浏览器、设备或应用整体检查真实流程，和单元测试的运行环境不同。 |
| `scripts`、`tools` | 工程脚本 | 导入数据、生成资料和打包常在这里。运行前核对输入、输出与影响范围。 |
| `docs`、`doc` | 说明与契约 | 先找架构、启动、接口与交付说明。功能变更后检查文档是否仍与实现一致。 |
| `lib`、`utils`、`common`、`shared` | 共享能力 | 工具、基础库或公共实现。改一个函数之前先找全部调用方，有些 lib 存放外部库。 |
| `include`、`inc` | 头文件 | C 和 C++ 对外声明、结构体与宏。更改接口要同步实现、调用者及相关构建目标。 |
| `forms`、`ui` | 界面描述 | 查设计器源文件和控件名，UI 生成物通常需要从这里重新生成。 |
| `res`、`resources` | 应用资源 | 包含布局、配置和图片。核对资源索引、构建清单和语言限定目录。 |
| `drivers`、`hal`、`bsp` | 底层与板级支持 | 先区分厂家库、板级配置和自有封装。改业务阈值通常不需要碰硬件驱动。 |
| `.github`、`workflows` | 协作与自动化 | .github/workflows 下的 YAML 常决定构建与检查条件。阅读触发分支和实际测试命令。 |
| `node_modules`、`.venv`、`venv`、`third_party`、`vendor` | 依赖与外部代码 | 第三方库或运行环境可能远比业务代码多。识别主语言时先排除，升级时回到依赖来源。 |
| `dist`、`build`、`out`、`release`、`target`、`.next`、`generated`、`__pycache__`、`coverage` | 生成结果 | 常为打包、编译、测试或缓存输出。回到源码与生成脚本修改，先核实仓库约定。 |
| `.git`、`.idea`、`.vscode` | 仓库或编辑器元数据 | Git 内部信息和编辑器设置不代表业务技术栈。启动配置可以提供调试入口线索。 |

## 文件速查

| 常见名称 | 用途 | 核对方法 |
|---|---|---|
| `README.md`、`README.rst` | 项目说明 | 先找启动命令、依赖、版本、环境和目录说明。再核对配置与实际导入，文档可能滞后。 |
| `package.json` | JavaScript 生态清单 | 看 scripts、dependencies、devDependencies 以及工作区配置。它也可能只负责前端工具，不能仅凭它断言 React。 |
| `package-lock.json`、`yarn.lock`、`pnpm-lock.yaml` | 依赖锁 | 记录具体解析版本。先看工程使用哪个包管理器，不要混用或手动替换解析记录。 |
| `tsconfig.json`、`jsconfig.json` | 语言工具配置 | 看源码范围、严格模式、路径别名。路径别名还要与运行或构建系统保持一致。 |
| `vite.config.ts`、`vite.config.js` | 构建和开发配置 | 检查插件、开发代理和构建路径。Vite 可以服务不同框架，不能单凭它判定前端类型。 |
| `next.config.js`、`next.config.mjs`、`next.config.ts` | Next.js 配置 | 结合 next 依赖与 app 或 pages 确认项目结构。配置常控制构建、图片或重定向。 |
| `pyproject.toml` | Python 项目清单 | 可能声明构建方式、依赖、命令入口，也可能只配置检查工具。核对 project 段及源码导入。 |
| `requirements.txt`、`Pipfile`、`poetry.lock`、`uv.lock` | Python 依赖与版本 | 识别依赖工具、框架和运行环境。清单可能引用其他文件，锁定结果通常由工具维护。 |
| `manage.py`、`wsgi.py`、`asgi.py` | Python 管理或服务入口 | manage.py 常调 Django 命令。WSGI 或 ASGI 是应用服务接口，需看实际加载哪个对象。 |
| `__init__.py`、`__main__.py` | Python 包入口线索 | 前者在包导入时执行，可能注册或创建对象。以 python -m 运行包时可从后者进入。 |
| `pom.xml` | Maven 项目描述 | 看模块、依赖、插件和 Java 版本。确认 Spring Boot 还需找 starter、启动类或注解。 |
| `build.gradle`、`build.gradle.kts`、`settings.gradle`、`settings.gradle.kts` | Gradle 构建脚本 | settings 决定包含哪些模块，build 描述插件和依赖。.kts 是脚本语言，不说明业务必用 Kotlin。 |
| `application.yml`、`application.yaml`、`application.properties` | 应用配置 | Spring 项目常用。查激活环境、端口、数据源以及部署参数是否覆盖。 |
| `AndroidManifest.xml` | Android 组件声明 | 从 MAIN、LAUNCHER 定位首屏，再看对应 Activity、布局与资源。 |
| `CMakeLists.txt`、`Makefile` | 原生构建入口 | 核对生成库还是程序、实际参与编译的源文件、头文件目录和链接依赖。两者都可能用于多种语言。 |
| `Dockerfile`、`compose.yaml`、`docker-compose.yml` | 容器与服务编排 | 前者描述镜像构建及启动，后者常配置服务关系、端口和挂载。查容器实际工作目录。 |
| `.env`、`.env.local`、`.env.example` | 环境配置 | .example 通常提供变量名和示例，真实值由部署或本机提供。只核对变量名与来源，不要分享密钥。 |
| `.gitignore` | 忽略规则 | 说明哪些未跟踪文件通常不纳入 Git。不能用于撤回已经提交的文件或替代配置管理。 |
| `index.html` | 网页入口线索 | 可能是整个静态页面，也可能只挂载应用。看 script、根节点和构建工具配置。 |
| `openapi.yaml`、`openapi.json` | HTTP 接口契约 | 看方法、路径、必填参数、字段类型和错误响应。与真实响应及前端类型交叉核对。 |

## 后缀速查

| 常见名称 | 用途 | 核对方法 |
|---|---|---|
| `.py`、`.pyw` | Python 源码 | 查启动命令、导入、函数调用和包路径。单个构建脚本不足以证明项目主语言。 |
| `.js`、`.mjs`、`.cjs` | JavaScript | 浏览器脚本或 Node.js 模块。.mjs 与 .cjs 常明确模块格式。根据入口和运行环境区分前后端。 |
| `.ts`、`.d.ts` | TypeScript 与类型声明 | .ts 可含业务逻辑，.d.ts 主要描述类型。改声明不代表运行时已经返回对应字段。 |
| `.tsx`、`.jsx` | 带 JSX 的组件或页面 | 可在代码中表达界面。通常结合导入和依赖判断具体库，不能仅凭后缀认定 React。 |
| `.vue`、`.svelte` | 单文件组件 | 常把组件结构、逻辑和样式放在同一文件。看路由和组件的引用关系判断影响范围。 |
| `.html`、`.htm`、`.jinja`、`.j2` | 网页与模板 | 确认是静态文件还是服务器或前端框架渲染，找模板变量的提供者。 |
| `.css`、`.scss`、`.less`、`.module.css` | 样式表 | 普通样式可能跨页生效，CSS 模块常局部生效。SCSS 与 Less 一般经过工具处理。 |
| `.java`、`.kt`、`.kts` | JVM 源码与脚本 | .java 表示 Java，.kt 表示 Kotlin，.kts 常见于 Kotlin 脚本。结合源码目录与插件判断目标平台。 |
| `.c`、`.cpp`、`.cc`、`.cxx` | 原生实现 | .c 通常是 C，后三者常为 C++。结合编译选项、目标和头文件确定实际编译方式。 |
| `.h`、`.hpp`、`.inl` | 声明与内联定义 | .h 可供 C 或 C++ 使用，.hpp 常见于 C++。模板与内联实现也可能就在头文件中。 |
| `.ui`、`.qrc`、`.qml`、`.pro` | Qt 工程文件 | 依次常表示设计器布局、资源清单、声明式界面和 qmake 项目描述。Python 与 C++ 都能使用 Qt。 |
| `.ioc`、`.ld`、`.s`、`.asm` | 硬件配置与底层输入 | 常见于硬件配置、链接脚本和启动汇编。结合芯片型号和构建说明定位自有应用。 |
| `.cs`、`.csproj`、`.sln` | C# 和 .NET 工程 | 依次是源代码、项目描述和解决方案。桌面窗口也可能只是另一种语言服务的外壳。 |
| `.go`、`.rs`、`.php`、`.rb`、`.swift`、`.dart` | 其他开发语言 | 依次常为 Go、Rust、PHP、Ruby、Swift、Dart。依赖清单和主入口是确认应用边界的下一步。 |
| `.json`、`.yaml`、`.yml`、`.toml`、`.ini`、`.properties` | 结构化数据与配置 | 内容可能是配置、依赖、接口示例、翻译或业务数据。先找读取它的代码和生效环境。 |
| `.xml` | 结构化描述 | 可能是 Android 布局、Maven 清单或业务数据。先看路径、文件名和根元素。 |
| `.sql`、`.db`、`.sqlite`、`.sqlite3` | 数据库脚本与数据文件 | .sql 常是可读语句，后几种可能是真实数据库。改结构先找迁移，避免把数据文件当作文本源码。 |
| `.csv`、`.tsv`、`.xlsx` | 表格数据 | 确定由生产导入器还是测试加载。列名和单位变化常需要同步调整解析与样本。 |
| `.test.tsx`、`.spec.ts`、`.test.js`、`.spec.js` | 测试文件 | 可能与组件放在同一目录。看 describe、test、expect 找目标行为与预期。 |
| `.md`、`.rst`、`.txt` | 说明和文本 | 看名称和加载方。README 常为说明，但 requirements.txt 和本课程教材都直接被程序读取。 |
| `.sh`、`.ps1`、`.bat`、`.cmd` | 自动化脚本 | 先辨别使用的 Shell、切换到哪个目录、调用什么程序，再判断是启动、测试还是发布。 |
| `.png`、`.jpg`、`.webp`、`.ico`、`.svg` | 图片与图标 | 确认是源素材还是构建后生成的副本。SVG 可读，其他常见格式一般是二进制。 |
| `.o`、`.obj`、`.a`、`.lib`、`.so`、`.dll` | 编译与链接产物 | 常为目标文件、静态库、导入库或动态库。要修改实现需找到源项目或调整依赖版本。 |
| `.exe`、`.apk`、`.jar`、`.class`、`.bin`、`.pyc` | 交付物或中间产物 | 依次可见于 Windows 程序、Android 安装包、Java 包与字节码、二进制和 Python 缓存。先找构建来源。 |
