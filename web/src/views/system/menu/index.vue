<!--
  菜单管理页面
  功能：菜单的增删改查，支持树形表格展示
  配色：深蓝 #0d2137 + 青色 #00bcd4
  注意：菜单为树形结构，无需分页
-->
<template>
  <div class="menu-management">
    <!-- 搜索条件区域 -->
    <el-card class="search-card" shadow="hover">
      <el-form :model="queryParams" inline class="search-form">
        <!-- 菜单名称搜索 -->
        <el-form-item label="菜单名称">
          <el-input
            v-model="queryParams.menuName"
            placeholder="请输入菜单名称"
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
        <el-button type="primary" :icon="Plus" @click="handleAdd()">新增菜单</el-button>
        <el-button :icon="Sort" @click="toggleExpandAll">{{ isExpandAll ? '折叠全部' : '展开全部' }}</el-button>
      </div>

      <!-- 菜单树形表格 -->
      <el-table
        v-if="refreshTable"
        :data="filteredTableData"
        v-loading="loading"
        row-key="id"
        :tree-props="{ children: 'children', hasChildren: 'hasChildren' }"
        :default-expand-all="isExpandAll"
        border
        style="width: 100%"
      >
        <!-- 菜单名称 -->
        <el-table-column prop="menuName" label="菜单名称" show-overflow-tooltip />
        <!-- 图标 -->
        <el-table-column label="图标" align="center">
          <template #default="{ row }">
            <el-icon v-if="row.icon"><component :is="row.icon" /></el-icon>
            <span v-else>--</span>
          </template>
        </el-table-column>
        <!-- 路径 -->
        <el-table-column prop="path" label="路径" show-overflow-tooltip />
        <!-- 排序号 -->
        <el-table-column prop="sortOrder" label="排序" align="center" />
        <!-- 类型列：目录/菜单/按钮 用不同颜色 tag 展示 -->
        <el-table-column label="类型" align="center">
          <template #default="{ row }">
            <el-tag v-if="row.menuType === 0" type="primary">目录</el-tag>
            <el-tag v-else-if="row.menuType === 1" type="success">菜单</el-tag>
            <el-tag v-else-if="row.menuType === 2" type="warning">按钮</el-tag>
          </template>
        </el-table-column>
        <!-- 状态列 -->
        <el-table-column label="状态" align="center">
          <template #default="{ row }">
            <el-tag :type="row.status === 1 ? 'success' : 'danger'">
              {{ row.status === 1 ? '正常' : '禁用' }}
            </el-tag>
          </template>
        </el-table-column>
        <!-- 操作列 -->
        <el-table-column label="操作" align="center">
          <template #default="{ row }">
            <el-button type="primary" link :icon="Plus" @click="handleAdd(row)" v-if="row.menuType !== 2">新增</el-button>
            <el-button type="primary" link :icon="Edit" @click="handleEdit(row)">编辑</el-button>
            <el-button type="danger" link :icon="Delete" @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 新增/编辑菜单弹窗 -->
    <el-dialog
      v-model="dialogVisible"
      :title="dialogTitle"
      width="580px"
      destroy-on-close
      @closed="resetForm"
    >
      <el-form
        ref="formRef"
        :model="formData"
        :rules="formRules"
        label-width="100px"
      >
        <!-- 上级菜单：树形选择器 -->
        <el-form-item label="上级菜单" prop="parentId">
          <el-tree-select
            v-model="formData.parentId"
            :data="menuTreeOptions"
            :props="{ value: 'id', label: 'menuName', children: 'children' }"
            placeholder="请选择上级菜单（为空则为顶级）"
            clearable
            check-strictly
            :render-after-expand="false"
            style="width: 100%"
          />
        </el-form-item>
        <!-- 菜单类型 -->
        <el-form-item label="菜单类型" prop="menuType">
          <el-radio-group v-model="formData.menuType">
            <el-radio :value="0">目录</el-radio>
            <el-radio :value="1">菜单</el-radio>
            <el-radio :value="2">按钮</el-radio>
          </el-radio-group>
        </el-form-item>
        <!-- 菜单名称 -->
        <el-form-item label="菜单名称" prop="menuName">
          <el-input v-model="formData.menuName" placeholder="请输入菜单名称" />
        </el-form-item>
        <!-- 图标（目录和菜单类型才展示） -->
        <el-form-item label="图标" v-if="formData.menuType !== 2">
          <el-input v-model="formData.icon" placeholder="请输入图标名称" />
        </el-form-item>
        <!-- 路径（目录和菜单类型才展示） -->
        <el-form-item label="路径" v-if="formData.menuType !== 2">
          <el-input v-model="formData.path" placeholder="请输入路由路径" />
        </el-form-item>
        <!-- 排序号 -->
        <el-form-item label="排序" prop="sortOrder">
          <el-input-number v-model="formData.sortOrder" :min="0" :max="999" controls-position="right" />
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
 * 菜单管理页面逻辑
 * 包含菜单树形列表展示、新增、编辑、删除等功能
 * 菜单数据为树形结构，无需分页
 */
import { ref, reactive, onMounted, computed, nextTick } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Refresh, Plus, Edit, Delete, Sort } from '@element-plus/icons-vue'
import request from '@/utils/request'
import { formatTime } from '@/utils/time'

// ==================== 列表相关 ====================

/** 完整的菜单树数据 */
const tableData = ref([])
/** 列表加载状态 */
const loading = ref(false)
/** 是否展开所有节点 */
const isExpandAll = ref(true)
/** 控制表格重新渲染（展开/折叠切换时使用） */
const refreshTable = ref(true)

/** 搜索参数 */
const queryParams = reactive({
  menuName: ''
})

/**
 * 获取菜单列表数据（树形结构）
 * 后端直接返回树形数据
 */
const fetchList = async () => {
  loading.value = true
  try {
    const res = await request.get('/menu/list')
    tableData.value = normalizeMenuTree(res.data || [])
  } catch (error) {
    console.error('获取菜单列表失败：', error)
  } finally {
    loading.value = false
  }
}

const normalizeMenuTree = (list = []) => {
  return list.map((item) => ({
    ...item,
    sortOrder: item.sortOrder ?? item.orderNum ?? 0,
    children: item.children ? normalizeMenuTree(item.children) : undefined
  }))
}

/**
 * 前端过滤菜单树
 * 根据菜单名称对树形数据进行递归筛选
 */
const filteredTableData = computed(() => {
  if (!queryParams.menuName) return tableData.value
  return filterTree(tableData.value, queryParams.menuName)
})

/**
 * 递归过滤树形数据
 * @param {Array} tree - 树形数据
 * @param {string} keyword - 搜索关键词
 * @returns {Array} 过滤后的树形数据
 */
const filterTree = (tree, keyword) => {
  return tree.reduce((result, node) => {
    // 子节点递归过滤
    const children = node.children ? filterTree(node.children, keyword) : []
    // 当前节点匹配或子节点有匹配
    if (node.menuName?.includes(keyword) || children.length > 0) {
      result.push({ ...node, children: children.length > 0 ? children : node.children })
    }
    return result
  }, [])
}

/** 搜索按钮点击 */
const handleSearch = () => {
  // 前端过滤，无需重新请求
}

/** 重置搜索条件 */
const handleReset = () => {
  queryParams.menuName = ''
}

/**
 * 切换展开/折叠全部节点
 * 通过销毁重建表格组件实现
 */
const toggleExpandAll = () => {
  refreshTable.value = false
  isExpandAll.value = !isExpandAll.value
  nextTick(() => {
    refreshTable.value = true
  })
}

// ==================== 弹窗表单相关 ====================

/** 弹窗显示状态 */
const dialogVisible = ref(false)
/** 是否为编辑模式 */
const isEdit = ref(false)
/** 弹窗标题 */
const dialogTitle = computed(() => (isEdit.value ? '编辑菜单' : '新增菜单'))
/** 提交按钮加载状态 */
const submitLoading = ref(false)
/** 表单引用 */
const formRef = ref(null)

/** 表单数据 */
const formData = reactive({
  id: undefined,
  parentId: undefined,
  menuType: 0,
  menuName: '',
  icon: '',
  path: '',
  sortOrder: 0,
  status: 1
})

/** 表单验证规则 */
const formRules = reactive({
  menuName: [{ required: true, message: '请输入菜单名称', trigger: 'blur' }],
  menuType: [{ required: true, message: '请选择菜单类型', trigger: 'change' }]
})

/**
 * 菜单树选项数据（上级菜单下拉使用）
 * 在完整数据基础上添加顶级选项
 */
const menuTreeOptions = computed(() => {
  return [{ id: 0, menuName: '顶级菜单', children: tableData.value }]
})

// ==================== 增删改操作 ====================

/**
 * 打开新增菜单弹窗
 * @param {Object} row - 当前行数据（作为上级菜单），可选
 */
const handleAdd = (row) => {
  isEdit.value = false
  if (row && row.id) {
    formData.parentId = row.id
  }
  dialogVisible.value = true
}

/**
 * 打开编辑菜单弹窗
 * @param {Object} row - 当前行数据
 */
const handleEdit = (row) => {
  isEdit.value = true
  Object.assign(formData, {
    id: row.id,
    parentId: row.parentId,
    menuType: row.menuType,
    menuName: row.menuName,
    icon: row.icon,
    path: row.path,
    sortOrder: row.sortOrder ?? row.orderNum ?? 0,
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
      // 编辑菜单
      await request.put(`/menu/${formData.id}`, formData)
      ElMessage.success('编辑菜单成功')
    } else {
      // 新增菜单
      await request.post('/menu', formData)
      ElMessage.success('新增菜单成功')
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
 * 删除菜单
 * @param {Object} row - 当前行数据
 */
const handleDelete = (row) => {
  ElMessageBox.confirm(`确认删除菜单「${row.menuName}」吗？删除后其子菜单也将被删除。`, '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await request.delete(`/menu/${row.id}`)
      ElMessage.success('删除成功')
      fetchList()
    } catch (error) {
      console.error('删除菜单失败：', error)
    }
  }).catch(() => {})
}

/** 弹窗关闭后重置表单数据 */
const resetForm = () => {
  formRef.value?.resetFields()
  Object.assign(formData, {
    id: undefined,
    parentId: undefined,
    menuType: 0,
    menuName: '',
    icon: '',
    path: '',
    sortOrder: 0,
    status: 1
  })
}

// ==================== 生命周期 ====================

/** 页面挂载后加载菜单列表 */
onMounted(() => {
  fetchList()
})
</script>

<style scoped>
/* 页面容器 */
.menu-management {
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
  gap: 8px;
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

/* 表格表头深蓝色 */
:deep(.el-table th.el-table__cell) {
  background-color: #0d2137;
  color: #ffffff;
}
</style>
