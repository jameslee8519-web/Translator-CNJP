<template>
  <div class="models-view">
    <!-- ガイド -->
    <el-alert type="info" :closable="false" show-icon style="margin-bottom:16px">
      <template #title>
        <strong>DeepSeek API</strong> または <strong>Ollama（ローカル）</strong> をサポートしています。
        まず「モデルを追加」でAPIキーとモデルIDを設定してください。
      </template>
    </el-alert>

    <div style="margin-bottom:16px">
      <el-button type="primary" @click="openCreateDialog">
        <el-icon><Plus /></el-icon>&nbsp;モデルを追加
      </el-button>
    </div>

    <!-- モデルカード一覧 -->
    <el-row v-if="models.length > 0" :gutter="16">
      <el-col
        v-for="model in models"
        :key="model.id"
        :xs="24"
        :sm="12"
        :lg="8"
        style="margin-bottom:16px"
      >
        <el-card class="model-card" shadow="hover">
          <div class="model-card-header">
            <div class="model-icon" :style="{ background: providerBg(model.provider) }">
              <el-icon size="22" :color="providerColor(model.provider)"><Cpu /></el-icon>
            </div>
            <div class="model-info">
              <div class="model-name">{{ model.name }}</div>
              <div class="model-tags">
                <el-tag size="small" :type="providerTagType(model.provider)">
                  {{ providerLabel(model.provider) }}
                </el-tag>
                <el-tag v-if="model.is_default" size="small" type="success">
                  <el-icon><Check /></el-icon> デフォルト
                </el-tag>
              </div>
            </div>
          </div>

          <div class="model-detail-row">
            <span class="detail-key">モデルID</span>
            <code class="detail-val-code">{{ model.model_id }}</code>
          </div>
          <div class="model-detail-row">
            <span class="detail-key">エンドポイント</span>
            <span class="detail-val-url">{{ model.base_url }}</span>
          </div>

          <el-divider style="margin:12px 0" />

          <div class="model-actions">
            <el-button
              size="small"
              :loading="testingId === model.id"
              @click="testModel(model)"
            >
              <el-icon><Connection /></el-icon>&nbsp;接続テスト
            </el-button>
            <el-button size="small" type="primary" plain @click="openEditDialog(model)">
              <el-icon><Edit /></el-icon>&nbsp;編集
            </el-button>
            <el-button size="small" type="danger" plain @click="deleteModel(model.id)">
              <el-icon><Delete /></el-icon>
            </el-button>
          </div>

          <!-- テスト結果 -->
          <div v-if="testResults[model.id]" class="test-result">
            <el-tag
              :type="testResults[model.id].success ? 'success' : 'danger'"
              size="small"
            >
              {{ testResults[model.id].success ? '✓ 接続成功' : '✗ 接続失敗' }}
              ({{ testResults[model.id].elapsed_ms }}ms)
            </el-tag>
            <div
              v-if="!testResults[model.id].success"
              class="test-error"
            >
              {{ testResults[model.id].message }}
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- モデル未設定 -->
    <el-empty
      v-else-if="!loading"
      description="モデルが設定されていません"
      :image-size="100"
    >
      <el-button type="primary" @click="openCreateDialog">今すぐ追加</el-button>
    </el-empty>

    <!-- 追加/編集ダイアログ -->
    <el-dialog
      v-model="dialogVisible"
      :title="editingModel ? 'モデルを編集' : 'モデルを追加'"
      width="560px"
    >
      <el-form :model="form" label-width="150px" label-position="right">
        <el-form-item label="表示名" required>
          <el-input v-model="form.name" placeholder="例: DeepSeek Chat" />
        </el-form-item>

        <el-form-item label="プロバイダ" required>
          <el-select v-model="form.provider" style="width:100%" @change="onProviderChange">
            <el-option label="DeepSeek" value="deepseek" />
            <el-option label="Ollama (ローカル)" value="ollama" />
            <el-option label="OpenAI 互換" value="openai" />
          </el-select>
        </el-form-item>

        <el-form-item label="APIエンドポイント" required>
          <el-input v-model="form.base_url" placeholder="例: https://api.deepseek.com" />
        </el-form-item>

        <el-form-item label="APIキー">
          <el-input
            v-model="form.api_key"
            type="password"
            show-password
            placeholder="Ollamaの場合は不要"
          />
        </el-form-item>

        <el-form-item label="モデルID" required>
          <el-input
            v-model="form.model_id"
            placeholder="例: deepseek-chat / qwen2.5:7b"
          />
        </el-form-item>

        <el-form-item label="デフォルトに設定">
          <el-switch v-model="form.is_default" />
          <span style="margin-left:8px;font-size:12px;color:#909399">
            翻訳時にデフォルトで使用するモデル
          </span>
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="dialogVisible = false">キャンセル</el-button>
        <el-button type="primary" :loading="saving" @click="saveModel">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { modelsApi } from '../api/index.js'

const models = ref([])
const loading = ref(false)
const saving = ref(false)
const dialogVisible = ref(false)
const editingModel = ref(null)
const testingId = ref(null)
const testResults = ref({})

const defaultForm = () => ({
  name: '',
  provider: 'deepseek',
  base_url: 'https://api.deepseek.com',
  api_key: '',
  model_id: 'deepseek-chat',
  is_default: false,
  is_active: true,
})
const form = ref(defaultForm())

const fetchModels = async () => {
  loading.value = true
  try {
    const res = await modelsApi.list()
    models.value = res.data
  } finally {
    loading.value = false
  }
}

const onProviderChange = (val) => {
  if (val === 'deepseek') {
    form.value.base_url = 'https://api.deepseek.com'
    form.value.model_id = 'deepseek-chat'
  } else if (val === 'ollama') {
    form.value.base_url = 'http://localhost:11434'
    form.value.model_id = 'qwen2.5:7b'
    form.value.api_key = ''
  } else {
    form.value.base_url = 'https://api.openai.com'
    form.value.model_id = 'gpt-4o-mini'
  }
}

const openCreateDialog = () => {
  editingModel.value = null
  form.value = defaultForm()
  dialogVisible.value = true
}

const openEditDialog = (model) => {
  editingModel.value = model
  form.value = { ...model }
  dialogVisible.value = true
}

const saveModel = async () => {
  if (!form.value.name || !form.value.base_url || !form.value.model_id) {
    ElMessage.warning('必須項目を入力してください')
    return
  }
  saving.value = true
  try {
    if (editingModel.value) {
      await modelsApi.update(editingModel.value.id, form.value)
      ElMessage.success('更新しました')
    } else {
      await modelsApi.create(form.value)
      ElMessage.success('追加しました')
    }
    dialogVisible.value = false
    fetchModels()
  } catch (err) {
    ElMessage.error(err.message)
  } finally {
    saving.value = false
  }
}

const deleteModel = async (id) => {
  try {
    await ElMessageBox.confirm('このモデル設定を削除しますか？', '確認', {
      type: 'warning',
      confirmButtonText: '削除',
      cancelButtonText: 'キャンセル',
    })
    await modelsApi.delete(id)
    ElMessage.success('削除しました')
    fetchModels()
  } catch {
    // キャンセル
  }
}

const testModel = async (model) => {
  testingId.value = model.id
  try {
    const res = await modelsApi.test(model.id)
    testResults.value = { ...testResults.value, [model.id]: res.data }
    if (res.data.success) {
      ElMessage.success(`接続成功 (${res.data.elapsed_ms}ms)`)
    } else {
      ElMessage.error('接続失敗: ' + res.data.message)
    }
  } catch (err) {
    testResults.value = {
      ...testResults.value,
      [model.id]: { success: false, message: err.message, elapsed_ms: 0 },
    }
  } finally {
    testingId.value = null
  }
}

const providerLabel = (p) =>
  ({ deepseek: 'DeepSeek', ollama: 'Ollama', openai: 'OpenAI' }[p] || p)

const providerColor = (p) =>
  ({ deepseek: '#409EFF', ollama: '#67C23A', openai: '#E6A23C' }[p] || '#909399')

const providerBg = (p) =>
  ({ deepseek: '#ecf5ff', ollama: '#f0f9eb', openai: '#fdf6ec' }[p] || '#f5f7fa')

const providerTagType = (p) =>
  ({ deepseek: 'primary', ollama: 'success', openai: 'warning' }[p] || 'info')

onMounted(fetchModels)
</script>

<style scoped>
.models-view {
  max-width: 1100px;
}

.model-card-header {
  display: flex;
  gap: 12px;
  align-items: flex-start;
  margin-bottom: 14px;
}

.model-icon {
  width: 44px;
  height: 44px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.model-name {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 6px;
}

.model-tags {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
}

.model-detail-row {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 6px;
  font-size: 13px;
}

.detail-key {
  color: #909399;
  white-space: nowrap;
  min-width: 80px;
}

.detail-val-code {
  background: #f5f7fa;
  padding: 2px 7px;
  border-radius: 4px;
  font-family: monospace;
  font-size: 12px;
  color: #409eff;
}

.detail-val-url {
  color: #606266;
  font-size: 12px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  max-width: 180px;
}

.model-actions {
  display: flex;
  gap: 8px;
}

.test-result {
  margin-top: 10px;
}

.test-error {
  margin-top: 4px;
  font-size: 12px;
  color: #f56c6c;
  word-break: break-all;
}
</style>
