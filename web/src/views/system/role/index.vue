<!--
  角色管理页面
  功能：角色的增删改查、菜单权限分配
  配色：深蓝 #0d2137 + 青色 #00bcd4
-->
<template>
  <div class="role-management">
    <!-- 搜索条件区域 -->
    <el-card class="search-card" shadow="hover">
      <el-form :model="queryParams" inline class="search-form">
        <!-- 角色名称搜索 -->
        <el-form-item label="角色名称">
          <el-input
            v-model="queryParams.roleName"
            placeholder="请输入角色名称"
            clearable
            @keyup.enter="handleSearch"
          />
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
        <el-button type="primary" :icon="Plus" @click="handleAdd">新增角色</el-button>
      </div>

      <!-- 角色列表表格 -->
      <el-table
        :data="tableData"
        v-loading="loading"
        stripe
        border
        style="width: 100%"
      >
        <el-table-column prop="roleName" label="角色名称" show-overflow-tooltip />
        <el-table-column prop="roleKey" label="角色标识" show-overflow-tooltip />
        <el-table-column prop="description" label="描述" show-overflow-tooltip />
        <!-- 状态列：使用 el-tag 展示 -->
        <el-table-column label="状态" align="center">
          <template #default="{ row }">
            <el-tag :type="row.status === 1 ? 'success' : 'danger'">
              {{ row.status === 1 ? '正常' : '禁用' }}
            </el-tag>
          </template>
        </el-table-column>
        <!-- 创建时间列 -->
        <el-table-column label="创建时间" show-overflow-tooltip>
          <template #default="{ row }">
            {{ formatTime(row.createTime) }}
          </template>
        </el-table-column>
        <!-- 操作列 -->
        <el-table-column label="操作" align="center">
          <template #default="{ row }">
            <el-button type="primary" link :icon="Edit" @click="handleEdit(row)">编辑</el-button>
            <el-button type="warning" link :icon="Setting" @click="handleAssignMenu(row)">分配菜单</el-button>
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

    <!-- 新增/编辑角色弹窗 -->
    <el-dialog
      v-model="dialogVisible"
      :title="dialogTitle"
      width="500px"
      destroy-on-close
      @closed="resetForm"
    >
      <el-form
        ref="formRef"
        :model="formData"
        :rules="formRules"
        label-width="80px"
      >
        <!-- 角色名称 -->
        <el-form-item label="角色名称" prop="roleName">
          <el-input v-model="formData.roleName" placeholder="请输入角色名称" />
        </el-form-item>
        <!-- 角色标识 -->
        <el-form-item label="角色标识" prop="roleKey">
          <el-input v-model="formData.roleKey" placeholder="请输入角色标识（如 admin）" />
        </el-form-item>
        <!-- 描述 -->
        <el-form-item label="描述" prop="description">
          <el-input
            v-model="formData.description"
            type="textarea"
            :rows="3"
            placeholder="请输入角色描述"
          />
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

    <!-- 分配菜单弹窗 -->
    <el-dialog
      v-model="menuDialogVisible"
      title="分配菜单权限"
      width="500px"
      destroy-on-close
    >
      <!-- 菜单树形控件 -->
      <el-tree
        ref="menuTreeRef"
        :data="menuTreeData"
        :props="treeProps"
        show-checkbox
        node-key="id"
        :default-checked-keys="checkedMenuIds"
        default-expand-all
        check-strictly
      />
      <!-- 弹窗底部按钮 -->
      <template #footer>
        <el-button @click="menuDialogVisible = false">取 消</el-button>
        <el-button type="primary" :loading="assignLoading" @click="handleSubmitAssign">确 定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
/**
 * 角色管理页面逻辑
 * 包含角色列表查询、新增、编辑、删除、分配菜单权限等功能
 */
import { ref, reactive, onMounted, computed, nextTick } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Refresh, Plus, Edit, Delete, Setting } from '@element-plus/icons-vue'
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
  roleName: ''
})

/**
 * 获取角色列表数据
 * 调用后端分页查询接口
 */
const fetchList = async () => {
  loading.value = true
  try {
    const res = await request.get('/role/list', { params: queryParams })
    tableData.value = res.data?.list || []
    total.value = res.data?.total || 0
  } catch (error) {
    console.error('获取角色列表失败：', error)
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
  queryParams.roleName = ''
  queryParams.page = 1
  fetchList()
}

// ==================== 弹窗表单相关 ====================

/** 弹窗显示状态 */
const dialogVisible = ref(false)
/** 是否为编辑模式 */
const isEdit = ref(false)
/** 弹窗标题 */
const dialogTitle = computed(() => (isEdit.value ? '编辑角色' : '新增角色'))
/** 提交按钮加载状态 */
const submitLoading = ref(false)
/** 表单引用 */
const formRef = ref(null)

/** 表单数据 */
const formData = reactive({
  id: undefined,
  roleName: '',
  roleKey: '',
  description: '',
  status: 1
})

/** 表单验证规则 */
const formRules = reactive({
  roleName: [{ required: true, message: '请输入角色名称', trigger: 'blur' }],
  roleKey: [{ required: true, message: '请输入角色标识', trigger: 'blur' }]
})

// ==================== 增删改操作 ====================

/** 打开新增角色弹窗 */
const handleAdd = () => {
  isEdit.value = false
  dialogVisible.value = true
}

/**
 * 打开编辑角色弹窗
 * @param {Object} row - 当前行数据
 */
const handleEdit = (row) => {
  isEdit.value = true
  Object.assign(formData, {
    id: row.id,
    roleName: row.roleName,
    roleKey: row.roleKey,
    description: row.description,
    status: row.status
  })
  dialogVisible.value = true
}

/** 提交表单（新增或编辑） */
const handleSubmit = async () => {
  // 表单校验
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return

  submitLoading.value = true
  try {
    if (isEdit.value) {
      // 编辑角色
      await request.put(`/role/${formData.id}`, formData)
      ElMessage.success('编辑角色成功')
    } else {
      // 新增角色
      await request.post('/role', formData)
      ElMessage.success('新增角色成功')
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
 * 删除角色
 * @param {Object} row - 当前行数据
 */
const handleDelete = (row) => {
  ElMessageBox.confirm(`确认删除角色「${row.roleName}」吗？`, '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await request.delete(`/role/${row.id}`)
      ElMessage.success('删除成功')
      fetchList()
    } catch (error) {
      console.error('删除角色失败：', error)
    }
  }).catch(() => {})
}

/** 弹窗关闭后重置表单数据 */
const resetForm = () => {
  formRef.value?.resetFields()
  Object.assign(formData, {
    id: undefined,
    roleName: '',
    roleKey: '',
    description: '',
    status: 1
  })
}

// ==================== 分配菜单相关 ====================

/** 分配菜单弹窗显示状态 */
const menuDialogVisible = ref(false)
/** 当前操作的角色 ID */
const currentRoleId = ref(undefined)
/** 菜单树数据 */
const menuTreeData = ref([])
/** 已勾选的菜单 ID 列表 */
const checkedMenuIds = ref([])
/** 分配菜单提交加载状态 */
const assignLoading = ref(false)
/** 菜单树引用 */
const menuTreeRef = ref(null)

/** 树形控件配置 */
const treeProps = {
  children: 'children',
  label: 'menuName'
}

/**
 * 获取所有菜单列表（树形结构）
 * 用于分配菜单弹窗中的树形展示
 */
const fetchMenuTree = async () => {
  try {
    const res = await request.get('/menu/tree')
    menuTreeData.value = res.data || []
  } catch (error) {
    console.error('获取菜单树失败：', error)
  }
}

/**
 * 打开分配菜单弹窗
 * @param {Object} row - 当前角色行数据
 */
const handleAssignMenu = async (row) => {
  currentRoleId.value = row.id
  // 拉取角色已分配菜单 ID 列表并回显
  const roleMenuRes = await request.get(`/role/menus/${row.id}`)
  checkedMenuIds.value = roleMenuRes.data || []
  await fetchMenuTree()
  menuDialogVisible.value = true
  nextTick(() => {
    menuTreeRef.value?.setCheckedKeys(checkedMenuIds.value)
  })
}

/** 提交分配菜单 */
const handleSubmitAssign = async () => {
  assignLoading.value = true
  try {
    // 获取当前树形控件中勾选的节点 + 半选节点
    const checkedKeys = menuTreeRef.value?.getCheckedKeys() || []
    const halfCheckedKeys = menuTreeRef.value?.getHalfCheckedKeys() || []
    const menuIds = [...checkedKeys, ...halfCheckedKeys]

    await request.put(`/role/menus/${currentRoleId.value}`, {
      menuIds
    })
    ElMessage.success('菜单分配成功')
    menuDialogVisible.value = false
    fetchList()
  } catch (error) {
    console.error('分配菜单失败：', error)
  } finally {
    assignLoading.value = false
  }
}

// ==================== 生命周期 ====================

/** 页面挂载后加载角色列表 */
onMounted(() => {
  fetchList()
})
</script>

<style scoped>
/* 页面容器 */
.role-management {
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
