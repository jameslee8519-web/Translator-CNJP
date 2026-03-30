<template>
  <div class="history-view">
    <el-card shadow="never">
      <!-- 検索フィルター -->
      <div class="filter-bar">
        <el-input
          v-model="filters.search"
          placeholder="原文・訳文を検索..."
          clearable
          style="width:260px"
          @keyup.enter="fetchHistory"
          @clear="fetchHistory"
        >
          <template #prefix><el-icon><Search /></el-icon></template>
        </el-input>

        <el-select
          v-model="filters.direction"
          placeholder="翻訳方向"
          clearable
          style="width:160px"
          @change="fetchHistory"
        >
          <el-option label="中文 → 日本語" value="zh2ja" />
          <el-option label="日本語 → 中文" value="ja2zh" />
        </el-select>

        <el-button type="primary" @click="fetchHistory">
          <el-icon><Search /></el-icon>&nbsp;検索
        </el-button>
        <el-button @click="resetFilters">リセット</el-button>

        <div style="margin-left:auto;display:flex;gap:8px;align-items:center">
          <el-button
            type="danger"
            plain
            size="small"
            :disabled="selectedIds.length === 0"
            @click="batchDelete"
          >
            選択削除 ({{ selectedIds.length }})
          </el-button>
          <el-tag type="info" size="small">合計 {{ total }} 件</el-tag>
        </div>
      </div>

      <!-- テーブル -->
      <el-table
        :data="historyList"
        v-loading="loading"
        @selection-change="handleSelectionChange"
        style="width:100%"
        row-key="id"
        stripe
      >
        <el-table-column type="selection" width="48" />

        <el-table-column label="時間" width="160">
          <template #default="{ row }">
            <span class="time-text">{{ formatDate(row.created_at) }}</span>
          </template>
        </el-table-column>

        <el-table-column label="原文" min-width="200">
          <template #default="{ row }">
            <div class="text-preview">{{ truncate(row.original_text, 60) }}</div>
          </template>
        </el-table-column>

        <el-table-column label="訳文" min-width="200">
          <template #default="{ row }">
            <div class="text-preview">
              {{ truncate(row.revised_text || row.translated_text, 60) }}
            </div>
            <el-tag v-if="row.is_revised" type="warning" size="small">修正済</el-tag>
          </template>
        </el-table-column>

        <el-table-column label="方向" width="130" align="center">
          <template #default="{ row }">
            <el-tag
              :type="row.direction === 'zh2ja' ? 'primary' : 'success'"
              size="small"
            >
              {{ row.direction === 'zh2ja' ? '中文→日本語' : '日本語→中文' }}
            </el-tag>
          </template>
        </el-table-column>

        <el-table-column label="モデル" prop="model_used" width="150" show-overflow-tooltip />

        <el-table-column label="操作" width="190" fixed="right">
          <template #default="{ row }">
            <el-button size="small" text type="primary" @click="viewDetail(row)">詳細</el-button>
            <el-button size="small" text type="success" @click="loadToWorkbench(row)">
              再利用
            </el-button>
            <el-button size="small" text type="danger" @click="deleteItem(row.id)">削除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- ページネーション -->
      <div class="pagination">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :total="total"
          :page-sizes="[10, 20, 50]"
          layout="total, sizes, prev, pager, next"
          background
          @size-change="fetchHistory"
          @current-change="fetchHistory"
        />
      </div>
    </el-card>

    <!-- 詳細ダイアログ -->
    <el-dialog v-model="detailVisible" title="翻訳詳細" width="780px" top="5vh">
      <div v-if="currentDetail" class="detail-content">
        <el-row :gutter="16">
          <el-col :span="12">
            <div class="detail-section">
              <div class="detail-label">
                <el-tag type="info" size="small">原文</el-tag>
                {{ currentDetail.source_lang === 'zh' ? '中文' : '日本語' }}
              </div>
              <div class="detail-text">{{ currentDetail.original_text }}</div>
            </div>
          </el-col>
          <el-col :span="12">
            <div class="detail-section">
              <div class="detail-label">
                <el-tag type="primary" size="small">AI訳文</el-tag>
                {{ currentDetail.target_lang === 'ja' ? '日本語' : '中文' }}
              </div>
              <div class="detail-text">{{ currentDetail.translated_text }}</div>
            </div>
          </el-col>
        </el-row>

        <div v-if="currentDetail.is_revised" style="margin-top:16px">
          <div class="detail-label">
            <el-tag type="warning" size="small">修正済</el-tag>
            人工修正後の訳文
          </div>
          <div class="detail-text revised">{{ currentDetail.revised_text }}</div>
        </div>

        <el-divider />

        <el-descriptions :column="3" size="small" border>
          <el-descriptions-item label="モデル">{{ currentDetail.model_used }}</el-descriptions-item>
          <el-descriptions-item label="スタイル">{{ styleLabel(currentDetail.style) }}</el-descriptions-item>
          <el-descriptions-item label="所要時間">{{ currentDetail.elapsed_ms }}ms</el-descriptions-item>
        </el-descriptions>

        <div v-if="currentDetail.glossary_hits.length > 0" style="margin-top:12px">
          <span style="font-size:13px;color:#606266">術語ヒット：</span>
          <el-tag
            v-for="hit in currentDetail.glossary_hits"
            :key="hit"
            type="warning"
            size="small"
            style="margin-left:4px"
          >{{ hit }}</el-tag>
        </div>
      </div>
      <template #footer>
        <el-button @click="detailVisible = false">閉じる</el-button>
        <el-button type="primary" @click="loadToWorkbench(currentDetail); detailVisible = false">
          ワークベンチで再利用
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { historyApi } from '../api/index.js'

const router = useRouter()
const loading = ref(false)
const historyList = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(20)
const selectedIds = ref([])
const detailVisible = ref(false)
const currentDetail = ref(null)
const filters = ref({ search: '', direction: '' })

const fetchHistory = async () => {
  loading.value = true
  try {
    const res = await historyApi.list({
      page: currentPage.value,
      limit: pageSize.value,
      search: filters.value.search || undefined,
      direction: filters.value.direction || undefined,
    })
    historyList.value = res.data.items
    total.value = res.data.total
  } catch (err) {
    ElMessage.error(err.message)
  } finally {
    loading.value = false
  }
}

const resetFilters = () => {
  filters.value = { search: '', direction: '' }
  currentPage.value = 1
  fetchHistory()
}

const handleSelectionChange = (rows) => {
  selectedIds.value = rows.map((r) => r.id)
}

const viewDetail = (row) => {
  currentDetail.value = row
  detailVisible.value = true
}

const loadToWorkbench = (row) => {
  if (!row) return
  sessionStorage.setItem('workbench_text', row.original_text)
  sessionStorage.setItem('workbench_direction', row.direction)
  router.push('/translate')
}

const deleteItem = async (id) => {
  try {
    await ElMessageBox.confirm('この翻訳履歴を削除しますか？', '確認', {
      type: 'warning',
      confirmButtonText: '削除',
      cancelButtonText: 'キャンセル',
    })
    await historyApi.delete(id)
    ElMessage.success('削除しました')
    fetchHistory()
  } catch {
    // キャンセル
  }
}

const batchDelete = async () => {
  if (selectedIds.value.length === 0) return
  try {
    await ElMessageBox.confirm(
      `選択した ${selectedIds.value.length} 件を削除しますか？`,
      '確認',
      { type: 'warning', confirmButtonText: '削除', cancelButtonText: 'キャンセル' }
    )
    await Promise.all(selectedIds.value.map((id) => historyApi.delete(id)))
    ElMessage.success(`${selectedIds.value.length} 件を削除しました`)
    selectedIds.value = []
    fetchHistory()
  } catch {
    // キャンセル
  }
}

const truncate = (text, len) => {
  if (!text) return ''
  return text.length > len ? text.slice(0, len) + '...' : text
}

const formatDate = (dateStr) => {
  const d = new Date(dateStr)
  return d.toLocaleString('ja-JP', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
  })
}

const styleLabel = (s) => {
  const map = { formal: 'ビジネス敬語', casual: '自然な口語', direct: '簡潔な直訳' }
  return map[s] || s
}

onMounted(fetchHistory)
</script>

<style scoped>
.history-view :deep(.el-card__body) {
  padding: 20px;
}

.filter-bar {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 16px;
  flex-wrap: wrap;
}

.time-text {
  font-size: 13px;
  color: #909399;
}

.text-preview {
  font-size: 13px;
  color: #303133;
  line-height: 1.5;
}

.pagination {
  margin-top: 16px;
  display: flex;
  justify-content: flex-end;
}

.detail-content {
  padding: 4px 0;
}

.detail-section {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.detail-label {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  font-weight: 600;
  color: #606266;
}

.detail-text {
  background: #f5f7fa;
  border-radius: 6px;
  padding: 12px;
  font-size: 14px;
  line-height: 1.8;
  min-height: 80px;
  color: #303133;
  white-space: pre-wrap;
  word-break: break-word;
}

.detail-text.revised {
  background: #fff9e6;
  border: 1px solid #ffd666;
}
</style>
