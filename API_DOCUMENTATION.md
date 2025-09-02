# 树脂计算器 API 文档

## 概述

树脂计算器API提供了完整的RESTful接口，支持树脂体积计算、项目模板管理、计算历史记录和用户反馈等功能。API使用Django REST Framework构建，支持OpenAPI 3.0规范。

## API文档访问

- **Swagger UI**: http://localhost:8001/api/docs/
- **OpenAPI Schema**: http://localhost:8001/api/schema/
- **Schema文件**: `schema.yml`

## 认证方式

API支持多种认证方式：
- **Token认证**: 在请求头中添加 `Authorization: Token <your-token>`
- **Session认证**: 基于Django会话的认证
- **匿名访问**: 部分端点支持匿名访问

## API端点总览

### 🧮 计算相关API

#### 1. 计算历史记录
- **GET** `/api/calculations/` - 获取计算历史列表
- **POST** `/api/calculations/` - 创建新的计算记录
- **GET** `/api/calculations/{id}/` - 获取特定计算记录
- **PUT** `/api/calculations/{id}/` - 更新计算记录
- **DELETE** `/api/calculations/{id}/` - 删除计算记录

**权限**: 登录用户只能访问自己的记录，游客用户基于会话访问

#### 2. 体积计算
- **POST** `/api/calculations/calculate/` - 执行树脂体积计算

**请求示例**:
```json
{
  "length": 10.0,
  "width": 5.0,
  "height": 2.0,
  "unit_system": "metric",
  "project_name": "我的项目",
  "resin_type": 1
}
```

**响应示例**:
```json
{
  "volume_ml": 100.0,
  "weight_grams": 110.0,
  "estimated_cost": 5.50,
  "project_name": "我的项目"
}
```

### 🧪 树脂类型API

- **GET** `/api/resin-types/` - 获取所有树脂类型
- **POST** `/api/resin-types/` - 创建新树脂类型（需要权限）
- **GET** `/api/resin-types/{id}/` - 获取特定树脂类型
- **PUT** `/api/resin-types/{id}/` - 更新树脂类型
- **DELETE** `/api/resin-types/{id}/` - 删除树脂类型

**权限**: 列表和详情支持匿名访问，增删改需要登录

### 📋 项目模板API

- **GET** `/api/templates/` - 获取所有项目模板
- **POST** `/api/templates/` - 创建新模板（需要权限）
- **GET** `/api/templates/{id}/` - 获取特定模板
- **PUT** `/api/templates/{id}/` - 更新模板
- **DELETE** `/api/templates/{id}/` - 删除模板

**权限**: 列表和详情支持匿名访问，增删改需要登录

### 💬 用户反馈API

- **GET** `/api/feedback/` - 获取反馈列表
- **POST** `/api/feedback/` - 提交新反馈（支持匿名）
- **GET** `/api/feedback/{id}/` - 获取特定反馈
- **PUT** `/api/feedback/{id}/` - 更新反馈
- **DELETE** `/api/feedback/{id}/` - 删除反馈

**权限**: 管理员可见所有反馈，用户只能看到自己的反馈

### 👤 用户管理API

- **GET** `/api/users/` - 获取用户列表
- **GET** `/api/users/{username}/` - 获取特定用户信息
- **GET** `/api/users/me/` - 获取当前用户信息

### 🔐 认证API

- **POST** `/api/auth-token/` - 获取认证Token

## 过滤和搜索

大部分API端点支持过滤、搜索和排序功能：

### 查询参数
- `search` - 全文搜索
- `ordering` - 排序字段
- 特定字段过滤（如 `resin_type`, `template_type` 等）

### 示例
```
GET /api/calculations/?search=bookmark&ordering=-created_at
GET /api/resin-types/?is_system=true
GET /api/templates/?template_type=jewelry
```

## 分页

API使用标准的Django REST Framework分页：

```json
{
  "count": 100,
  "next": "http://localhost:8001/api/calculations/?page=2",
  "previous": null,
  "results": [...]
}
```

## 错误处理

API使用标准HTTP状态码：

- `200` - 成功
- `201` - 创建成功
- `400` - 请求错误
- `401` - 未认证
- `403` - 权限不足
- `404` - 资源不存在
- `500` - 服务器错误

错误响应格式：
```json
{
  "detail": "错误描述",
  "field_errors": {
    "field_name": ["字段错误信息"]
  }
}
```

## 使用示例

### Python示例
```python
import requests

# 获取树脂类型列表
response = requests.get('http://localhost:8001/api/resin-types/')
resin_types = response.json()

# 执行计算
calc_data = {
    "length": 10.0,
    "width": 5.0, 
    "height": 2.0,
    "unit_system": "metric",
    "project_name": "测试项目"
}
response = requests.post(
    'http://localhost:8001/api/calculations/calculate/',
    json=calc_data,
    headers={'Authorization': 'Token your-token-here'}
)
result = response.json()
```

### JavaScript示例
```javascript
// 获取项目模板
fetch('/api/templates/')
  .then(response => response.json())
  .then(data => console.log(data));

// 提交反馈
const feedback = {
  subject: "功能建议",
  description: "希望添加更多模板",
  feedback_type: "feature",
  email: "user@example.com"
};

fetch('/api/feedback/', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify(feedback)
})
.then(response => response.json())
.then(data => console.log(data));
```

## 开发和测试

### 运行测试脚本
```bash
python test_api.py
```

### 启动开发服务器
```bash
python manage.py runserver 8001
```

### 生成API文档
```bash
python manage.py spectacular --file schema.yml
```

## 技术栈

- **Django REST Framework** - API框架
- **drf-spectacular** - OpenAPI文档生成
- **django-filter** - 过滤功能
- **Django** - 后端框架

## 版本信息

- **API版本**: 1.0.0
- **Django版本**: 5.1.11
- **DRF版本**: 3.15.2

## 联系方式

如有问题或建议，请通过以下方式联系：
- 提交Issue到项目仓库
- 使用API反馈功能: `/api/feedback/`
