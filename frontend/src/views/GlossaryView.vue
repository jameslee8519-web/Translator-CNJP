<template>
  <div class="glossary-view">
    <el-card shadow="never">
      <!-- 操作バー -->
      <div class="action-bar">
        <el-button type="primary" @click="openCreateDialog">
          <el-icon><Plus /></el-icon>&nbsp;術語を追加
        </el-button>

        <el-input
          v-model="search"
          placeholder="術語を検索..."
          clearable
          style="width:240px"
          @input="fetchGlossary"
          @clear="fetchGlossary"
        >
          <template #prefix><el-icon><Search /></el-icon></template>
        </el-input>

        <el-select
          v-model="filterActive"
          placeholder="状態"
          clearable
          style="width:120px"
          @change="fetchGlossary"
        >
          <el-option label="有効のみ" :value="true" />
          <el-option label="無効のみ" :value="false" />
        </el-select>

        <el-tag type="info" style="margin-left:auto">計 {{ entries.length }} 件</el-tag>
      </div>

      <!-- テーブル -->
      <el-table :data="entries" v-loading="loading" stripe style="width:100%">
        <el-table-column label="中文術語" prop="zh_term" min-width="160" />
        <el-table-column label="日本語術語" prop="ja_term" min-width="160" />

        <el-table-column label="カテゴリ" width="120">
          <template #default="{ row }">
            <el-tag v-if="row.category" size="small" type="info">{{ row.category }}</el-tag>
            <span v-else class="muted">—</span>
          </template>
        </el-table-column>

        <el-table-column label="優先度" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="row.is_forced ? 'danger' : 'info'" size="small">
              {{ row.is_forced ? '必須' : '推奨' }}
            </el-tag>
          </template>
        </el-table-column>

        <el-table-column label="状態" width="90" align="center">
          <template #default="{ row }">
            <el-switch
              :model-value="row.is_active"
              size="small"
              @change="(val) => toggleActive(row, val)"
            />
          </template>
        </el-table-column>

        <el-table-column label="備考" min-width="120" show-overflow-tooltip>
          <template #default="{ row }">
            <span :class="row.note ? '' : 'muted'">{{ row.note || '—' }}</span>
          </template>
        </el-table-column>

        <el-table-column label="操作" width="130" fixed="right">
          <template #default="{ row }">
            <el-button size="small" text type="primary" @click="openEditDialog(row)">
              編集
            </el-button>
            <el-button size="small" text type="danger" @click="deleteEntry(row.id)">
              削除
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 追加/編集ダイアログ -->
    <el-dialog
      v-model="dialogVisible"
      :title="editingEntry ? '術語を編集' : '術語を追加'"
      width="500px"
      @close="resetForm"
    >
      <el-form :model="form" label-width="120px" label-position="right">
        <el-form-item label="中文術語" required>
          <el-input v-model="form.zh_term" placeholder="例: 品質管理" />
        </el-form-item>
        <el-form-item label="日本語術語" required>
          <el-input v-model="form.ja_term" placeholder="例: 品質管理" />
        </el-form-item>
        <el-form-item label="カテゴリ">
          <el-input v-model="form.category" placeholder="例: 製造、人事、製品名" />
        </el-form-item>
        <el-form-item label="必須使用">
          <div style="display:flex;align-items:center;gap:10px">
            <el-switch v-model="form.is_forced" />
            <span style="font-size:12px;color:#909399">
              ONにするとAIに必ずこの訳語を使わせます
            </span>
          </div>
        </el-form-item>
        <el-form-item label="備考">
          <el-input
            v-model="form.note"
            type="textarea"
            :rows="2"
            placeholder="用途・注意事項など"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">キャンセル</el-button>
        <el-button type="primary" :loading="saving" @click="saveEntry">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { glossaryApi } from '../api/index.js'

const entries = ref([])
const loading = ref(false)
const saving = ref(false)
const search = ref('')
const filterActive = ref(undefined)
const dialogVisible = ref(false)
const editingEntry = ref(null)

const defaultForm = () => ({
  zh_term: '',
  ja_term: '',
  category: '',
  is_forced: false,
  is_active: true,
  note: '',
})
const form = ref(defaultForm())

const fetchGlossary = async () => {
  loading.value = true
  try {
    const res = await glossaryApi.list({
      search: search.value || undefined,
      is_active: filterActive.value,
    })
    entries.value = res.data
  } catch (err) {
    ElMessage.error(err.message)
  } finally {
    loading.value = false
  }
}

const openCreateDialog = () => {
  editingEntry.value = null
  form.value = defaultForm()
  dialogVisible.value = true
}

const openEditDialog = (entry) => {
  editingEntry.value = entry
  form.value = { ...entry }
  dialogVisible.value = true
}

const resetForm = () => {
  form.value = defaultForm()
  editingEntry.value = null
}

const saveEntry = async () => {
  if (!form.value.zh_term.trim() || !form.value.ja_term.trim()) {
    ElMessage.warning('中文術語と日本語術語は必須です')
    return
  }
  saving.value = true
  try {
    if (editingEntry.value) {
      await glossaryApi.update(editingEntry.value.id, form.value)
      ElMessage.success('更新しました')
    } else {
      await glossaryApi.create(form.value)
      ElMessage.success('追加しました')
    }
    dialogVisible.value = false
    fetchGlossary()
  } catch (err) {
    ElMessage.error(err.message)
  } finally {
    saving.value = false
  }
}

const toggleActive = async (entry, val) => {
  try {
    await glossaryApi.update(entry.id, { is_active: Boolean(val) })
    entry.is_active = Boolean(val)
  } catch (err) {
    ElMessage.error(err.message)
    // ロールバック
    entry.is_active = !val
  }
}

const deleteEntry = async (id) => {
  try {
    await ElMessageBox.confirm('この術語を削除しますか？', '確認', {
      type: 'warning',
      confirmButtonText: '削除',
      cancelButtonText: 'キャンセル',
    })
    await glossaryApi.delete(id)
    ElMessage.success('削除しました')
    fetchGlossary()
  } catch {
    // キャンセル
  }
}

onMounted(fetchGlossary)
</script>

<style scoped>
.glossary-view :deep(.el-card__body) {
  padding: 20px;
}

.action-bar {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 16px;
  flex-wrap: wrap;
}

.muted {
  color: #c0c4cc;
  font-size: 13px;
}
</style>
