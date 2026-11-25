<!--
  用户管理页面
  功能：用户的增删改查、头像上传、角色分配、状态管理
  配色：深蓝 #0d2137 + 青色 #00bcd4
-->
<template>
  <div class="user-management">
    <!-- 搜索条件区域 -->
    <el-card class="search-card" shadow="hover">
      <el-form :model="queryParams" inline class="search-form">
        <!-- 用户名搜索 -->
        <el-form-item label="用户名">
          <el-input
            v-model="queryParams.username"
            placeholder="请输入用户名"
            clearable
            @keyup.enter="handleSearch"
          />
        </el-form-item>
        <!-- 状态下拉筛选 -->
        <el-form-item label="状态">
          <el-select
            v-model="queryParams.status"
            placeholder="全部"
            clearable
            style="min-width: 160px"
          >
            <el-option label="正常" :value="1" />
            <el-option label="禁用" :value="0" />
          </el-select>
        </el-form-item>
        <!-- 搜索与重置按钮 -->
        <el-form-item>
          <el-button type="primary" :icon="Search" @click="handleSearch">搜索</el-button>
          <el-button :icon="Refresh" @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 操作按钮与数据表格区域 -->
    <el-card class="table-card" shadow="hover">
      <!-- 顶部操作栏 -->
      <div class="table-toolbar">
        <el-button type="primary" :icon="Plus" @click="handleAdd">新增用户</el-button>
      </div>

      <!-- 用户列表表格 -->
      <el-table
        :data="tableData"
        v-loading="loading"
        stripe
        border
        style="width: 100%"
      >
        <el-table-column prop="username" label="用户名" show-overflow-tooltip />
        <el-table-column prop="nickname" label="昵称" show-overflow-tooltip />
        <el-table-column prop="email" label="邮箱" show-overflow-tooltip />
        <el-table-column prop="phone" label="手机" show-overflow-tooltip />
        <!-- 头像列：使用 el-avatar 展示 -->
        <el-table-column label="头像" align="center">
          <template #default="{ row }">
            <el-avatar :size="36" :src="row.avatar" />
          </template>
        </el-table-column>
        <!-- 状态列：使用 el-tag 展示 -->
        <el-table-column label="状态" align="center">
          <template #default="{ row }">
            <el-tag :type="row.status === 1 ? 'success' : 'danger'">
              {{ row.status === 1 ? '正常' : '禁用' }}
            </el-tag>
          </template>
        </el-table-column>
        <!-- 创建时间列：使用 formatTime 格式化 -->
        <el-table-column label="创建时间" show-overflow-tooltip>
          <template #default="{ row }">
            {{ formatTime(row.createTime) }}
          </template>
        </el-table-column>
        <!-- 操作列 -->
        <el-table-column label="操作" align="center">
          <template #default="{ row }">
            <el-button type="primary" link :icon="Edit" @click="handleEdit(row)">编辑</el-button>
            <el-button type="danger" link :icon="Delete" @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页组件 -->
      <div class="pagination-wrapper">
        <el-pagination
          v-model:current-page="queryParams.page"
          v-model:page-size="queryParams.pageSize"
          :page-sizes="[10, 20, 50, 100]"
          :total="total"
          layout="total, sizes, prev, pager, next, jumper"
          background
          @size-change="fetchList"
          @current-change="fetchList"
        />
      </div>
    </el-card>

    <!-- 新增/编辑用户弹窗 -->
    <el-dialog
      v-model="dialogVisible"
      :title="dialogTitle"
      width="560px"
      destroy-on-close
      @closed="resetForm"
    >
      <el-form
        ref="formRef"
        :model="formData"
        :rules="formRules"
        label-width="80px"
      >
        <!-- 用户名 -->
        <el-form-item label="用户名" prop="username">
          <el-input v-model="formData.username" placeholder="请输入用户名" />
        </el-form-item>
        <!-- 昵称 -->
        <el-form-item label="昵称" prop="nickname">
          <el-input v-model="formData.nickname" placeholder="请输入昵称" />
        </el-form-item>
        <!-- 邮箱 -->
        <el-form-item label="邮箱" prop="email">
          <el-input v-model="formData.email" placeholder="请输入邮箱" />
        </el-form-item>
        <!-- 手机 -->
        <el-form-item label="手机" prop="phone">
          <el-input v-model="formData.phone" placeholder="请输入手机号" />
        </el-form-item>
        <!-- 密码：新增必填，编辑可选 -->
        <el-form-item label="密码" :prop="isEdit ? '' : 'password'">
          <el-input
            v-model="formData.password"
            type="password"
            :placeholder="isEdit ? '不填则不修改密码' : '请输入密码'"
            show-password
          />
        </el-form-item>
        <!-- 头像上传 -->
        <el-form-item label="头像">
          <el-upload
            class="avatar-uploader"
            action="/api/upload/file"
            :headers="uploadHeaders"
            :show-file-list="false"
            :on-success="handleAvatarSuccess"
            :before-upload="beforeAvatarUpload"
            accept="image/*"
          >
            <el-avatar
              v-if="formData.avatar"
              :size="80"
              :src="formData.avatar"
            />
            <el-icon v-else class="avatar-uploader-icon"><Plus /></el-icon>
          </el-upload>
        </el-form-item>
        <!-- 角色下拉选择 -->
        <el-form-item label="角色" prop="roleId">
          <el-select
            v-model="formData.roleId"
            placeholder="请选择角色"
            style="width: 100%"
          >
            <el-option
              v-for="role in roleList"
              :key="role.id"
              :label="role.roleName"
              :value="role.id"
            />
          </el-select>
        </el-form-item>
        <!-- 状态开关 -->
        <el-form-item label="状态">
          <el-switch
            v-model="formData.status"
            :active-value="1"
            :inactive-value="0"
            active-text="正常"
            inactive-text="禁用"
          />
        </el-form-item>
      </el-form>
      <!-- 弹窗底部按钮 -->
      <template #footer>
        <el-button @click="dialogVisible = false">取 消</el-button>
        <el-button type="primary" :loading="submitLoading" @click="handleSubmit">确 定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
/**
 * 用户管理页面逻辑
 * 包含用户列表查询、新增、编辑、删除、头像上传等功能
 */
import { ref, reactive, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Refresh, Plus, Edit, Delete } from '@element-plus/icons-vue'
import request from '@/utils/request'
import { formatTime } from '@/utils/time'

// ==================== 列表相关 ====================

/** 表格数据 */
const tableData = ref([])
/** 数据总量（分页） */
const total = ref(0)
/** 列表加载状态 */
const loading = ref(false)

/** 查询参数 */
const queryParams = reactive({
  page: 1,
  pageSize: 10,
  username: '',
  status: undefined
})

/**
 * 获取用户列表数据
 * 调用后端分页查询接口
 */
const fetchList = async () => {
  loading.value = true
  try {
    const res = await request.get('/user/list', { params: queryParams })
    tableData.value = res.data?.list || []
    total.value = res.data?.total || 0
  } catch (error) {
    console.error('获取用户列表失败：', error)
  } finally {
    loading.value = false
  }
}

/** 搜索按钮点击：重置页码后查询 */
const handleSearch = () => {
  queryParams.page = 1
  fetchList()
}

/** 重置搜索条件 */
const handleReset = () => {
  queryParams.username = ''
  queryParams.status = undefined
  queryParams.page = 1
  fetchList()
}

// ==================== 弹窗表单相关 ====================

/** 弹窗显示状态 */
const dialogVisible = ref(false)
/** 是否为编辑模式 */
const isEdit = ref(false)
/** 弹窗标题（根据编辑/新增动态变更） */
const dialogTitle = computed(() => (isEdit.value ? '编辑用户' : '新增用户'))
/** 提交按钮加载状态 */
const submitLoading = ref(false)
/** 表单引用 */
const formRef = ref(null)

/** 表单数据 */
const formData = reactive({
  id: undefined,
  username: '',
  nickname: '',
  email: '',
  phone: '',
  password: '',
  avatar: '',
  roleId: undefined,
  status: 1
})

/** 表单验证规则 */
const formRules = reactive({
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  nickname: [{ required: true, message: '请输入昵称', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }]
})

/** 角色列表（下拉选择用） */
const roleList = ref([])

/**
 * 获取角色列表
 * 用于新增/编辑弹窗中的角色下拉
 */
const fetchRoleList = async () => {
  try {
    const res = await request.get('/role/all')
    roleList.value = res.data?.list || res.data || []
  } catch (error) {
    console.error('获取角色列表失败：', error)
  }
}

// ==================== 上传相关 ====================

/** 上传请求头（携带 token） */
const uploadHeaders = computed(() => ({
  Authorization: `Bearer ${localStorage.getItem('token') || ''}`
}))

/**
 * 头像上传成功回调
 * @param {Object} response - 上传接口返回数据
 */
const handleAvatarSuccess = (response) => {
  if (response.code === 200) {
    formData.avatar = response.data?.url || response.data
    ElMessage.success('头像上传成功')
  } else {
    ElMessage.error(response.message || '头像上传失败')
  }
}

/**
 * 头像上传前校验
 * 限制文件类型和大小
 * @param {File} file - 待上传文件
 */
const beforeAvatarUpload = (file) => {
  const isImage = file.type.startsWith('image/')
  const isLt2M = file.size / 1024 / 1024 < 2
  if (!isImage) {
    ElMessage.error('只能上传图片文件！')
    return false
  }
  if (!isLt2M) {
    ElMessage.error('图片大小不能超过 2MB！')
    return false
  }
  return true
}

// ==================== 增删改操作 ====================

/** 打开新增用户弹窗 */
const handleAdd = () => {
  isEdit.value = false
  dialogVisible.value = true
  fetchRoleList()
}

/**
 * 打开编辑用户弹窗
 * @param {Object} row - 当前行数据
 */
const handleEdit = (row) => {
  isEdit.value = true
  Object.assign(formData, {
    id: row.id,
    username: row.username,
    nickname: row.nickname,
    email: row.email,
    phone: row.phone,
    password: '',
    avatar: row.avatar,
    roleId: row.roleId,
    status: row.status
  })
  dialogVisible.value = true
  fetchRoleList()
}

/** 提交表单（新增或编辑） */
const handleSubmit = async () => {
  // 表单校验
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return

  submitLoading.value = true
  try {
    if (isEdit.value) {
      // 编辑用户
      await request.put(`/user/${formData.id}`, formData)
      ElMessage.success('编辑用户成功')
    } else {
      // 新增用户
      await request.post('/user', formData)
      ElMessage.success('新增用户成功')
    }
    dialogVisible.value = false
    fetchList()
  } catch (error) {
    console.error('提交失败：', error)
  } finally {
    submitLoading.value = false
  }
}

/**
 * 删除用户
 * @param {Object} row - 当前行数据
 */
const handleDelete = (row) => {
  ElMessageBox.confirm(`确认删除用户「${row.username}」吗？`, '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await request.delete(`/user/${row.id}`)
      ElMessage.success('删除成功')
      fetchList()
    } catch (error) {
      console.error('删除用户失败：', error)
    }
  }).catch(() => {})
}

/** 弹窗关闭后重置表单数据 */
const resetForm = () => {
  formRef.value?.resetFields()
  Object.assign(formData, {
    id: undefined,
    username: '',
    nickname: '',
    email: '',
    phone: '',
    password: '',
    avatar: '',
    roleId: undefined,
    status: 1
  })
}

// ==================== 生命周期 ====================

/** 页面挂载后加载用户列表 */
onMounted(() => {
  fetchList()
})
</script>

<style scoped>
/* 页面容器 */
.user-management {
  padding: 16px;
}

/* 搜索卡片 */
.search-card {
  margin-bottom: 16px;
}
.search-card :deep(.el-card__body) {
  padding-bottom: 2px;
}

/* 表格工具栏 */
.table-toolbar {
  margin-bottom: 16px;
  display: flex;
  justify-content: flex-start;
}

/* 分页容器 */
.pagination-wrapper {
  display: flex;
  justify-content: flex-end;
  margin-top: 16px;
}

/* 头像上传样式 */
.avatar-uploader {
  display: flex;
  align-items: center;
  justify-content: center;
}
.avatar-uploader :deep(.el-upload) {
  border: 1px dashed #d9d9d9;
  border-radius: 6px;
  cursor: pointer;
  width: 80px;
  height: 80px;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: border-color 0.3s;
}
.avatar-uploader :deep(.el-upload:hover) {
  border-color: #00bcd4;
}
.avatar-uploader-icon {
  font-size: 24px;
  color: #8c939d;
}

/* 主题色按钮覆盖 */
:deep(.el-button--primary) {
  background-color: #00bcd4;
  border-color: #00bcd4;
}
:deep(.el-button--primary:hover) {
  background-color: #00a5bb;
  border-color: #00a5bb;
}

/* 分页组件主题色 */
:deep(.el-pagination.is-background .el-pager li.is-active) {
  background-color: #00bcd4;
}

/* 表格表头深蓝色 */
:deep(.el-table th.el-table__cell) {
  background-color: #0d2137;
  color: #ffffff;
}
</style>
