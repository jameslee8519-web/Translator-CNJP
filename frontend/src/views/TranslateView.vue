<template>
  <div class="translate-view">
    <!-- ツールバー -->
    <el-card class="toolbar-card" shadow="never">
      <div class="toolbar">
        <div class="toolbar-group">
          <span class="group-label">翻訳方向</span>
          <el-radio-group v-model="direction" size="default">
            <el-radio-button value="auto">
              <el-icon style="margin-right:4px"><MagicStick /></el-icon>自動認識
            </el-radio-button>
            <el-radio-button value="zh2ja">中文 → 日本語</el-radio-button>
            <el-radio-button value="ja2zh">日本語 → 中文</el-radio-button>
          </el-radio-group>
        </div>

        <div class="toolbar-group">
          <span class="group-label">スタイル</span>
          <el-select v-model="style" size="default" style="width:150px">
            <el-option label="ビジネス敬語" value="formal" />
            <el-option label="自然な口語" value="casual" />
            <el-option label="簡潔な直訳" value="direct" />
          </el-select>
        </div>

        <div class="toolbar-group">
          <span class="group-label">モデル</span>
          <el-select
            v-model="selectedModelId"
            size="default"
            style="width:180px"
            placeholder="デフォルト"
            clearable
          >
            <el-option
              v-for="model in models"
              :key="model.id"
              :label="model.name"
              :value="model.id"
            />
          </el-select>
        </div>

        <div class="toolbar-actions">
          <el-button
            type="primary"
            size="default"
            :loading="loading"
            :disabled="!inputText.trim()"
            @click="handleTranslate"
          >
            <el-icon v-if="!loading"><Right /></el-icon>
            翻訳
            <span class="shortcut-hint">Ctrl+↵</span>
          </el-button>
          <el-button size="default" :disabled="!inputText.trim()" @click="clearAll">
            <el-icon><Delete /></el-icon>
            クリア
          </el-button>
        </div>
      </div>
    </el-card>

    <!-- モデル未設定の警告 -->
    <el-alert
      v-if="showModelWarning"
      type="warning"
      show-icon
      :closable="false"
      style="margin-bottom:0"
    >
      <template #title>
        モデルが設定されていません。
        <router-link to="/models" style="color:#E6A23C;font-weight:600;margin-left:4px">
          モデル設定ページ
        </router-link>
        でAPIキーを設定してください。
      </template>
    </el-alert>

    <!-- 翻訳エリア -->
    <div class="translate-area">
      <!-- 原文エリア -->
      <el-card class="text-card" shadow="never">
        <div class="text-card-header">
          <span class="lang-label">
            <el-icon><Edit /></el-icon>
            {{ sourceLangLabel }}
          </span>
          <div class="card-actions">
            <span class="char-count">{{ inputText.length }} 文字</span>
            <el-tooltip content="クリップボードから貼り付け">
              <el-button size="small" text circle @click="pasteFromClipboard">
                <el-icon><DocumentCopy /></el-icon>
              </el-button>
            </el-tooltip>
          </div>
        </div>
        <el-input
          v-model="inputText"
          type="textarea"
          :rows="15"
          :placeholder="inputPlaceholder"
          resize="none"
          class="text-input"
          @keydown.ctrl.enter.prevent="handleTranslate"
          @keydown.meta.enter.prevent="handleTranslate"
        />
      </el-card>

      <!-- 方向切替ボタン -->
      <div class="swap-area">
        <el-tooltip content="翻訳方向を入れ替え">
          <div class="swap-btn" @click="swapDirection">
            <el-icon size="18"><Sort /></el-icon>
          </div>
        </el-tooltip>
      </div>

      <!-- 訳文エリア -->
      <el-card class="text-card" shadow="never">
        <div class="text-card-header">
          <span class="lang-label">
            <el-icon><Tickets /></el-icon>
            {{ targetLangLabel }}
          </span>
          <div class="card-actions">
            <span class="char-count">{{ outputText.length }} 文字</span>
            <el-tooltip content="訳文をコピー">
              <el-button
                size="small"
                text
                circle
                :disabled="!outputText"
                @click="copyOutput"
              >
                <el-icon><CopyDocument /></el-icon>
              </el-button>
            </el-tooltip>
            <el-tooltip content="再翻訳">
              <el-button
                size="small"
                text
                circle
                :disabled="!inputText.trim() || loading"
                @click="handleTranslate"
              >
                <el-icon><Refresh /></el-icon>
              </el-button>
            </el-tooltip>
          </div>
        </div>

        <!-- ローディング -->
        <div v-if="loading" class="loading-area">
          <el-icon class="spin-icon" size="36" color="#409EFF"><Loading /></el-icon>
          <p class="loading-text">AI翻訳中...</p>
        </div>

        <el-input
          v-else
          v-model="outputText"
          type="textarea"
          :rows="15"
          placeholder="翻訳結果がここに表示されます"
          resize="none"
          class="text-output"
        />
      </el-card>
    </div>

    <!-- ステータスバー -->
    <el-card v-if="lastResult" class="status-bar" shadow="never">
      <div class="status-items">
        <div class="status-item">
          <el-icon color="#409EFF"><InfoFilled /></el-icon>
          <span>認識言語：<strong>{{ lastResult.source_lang === 'zh' ? '中文' : '日本語' }}</strong></span>
        </div>
        <div class="status-item">
          <el-icon color="#67C23A"><Cpu /></el-icon>
          <span>モデル：<strong>{{ lastResult.model_used }}</strong></span>
        </div>
        <div class="status-item">
          <el-icon color="#909399"><Timer /></el-icon>
          <span>所要時間：<strong>{{ lastResult.elapsed_ms }}ms</strong></span>
        </div>
        <div v-if="lastResult.glossary_hits.length > 0" class="status-item">
          <el-icon color="#E6A23C"><Collection /></el-icon>
          <span>術語ヒット：</span>
          <el-tag
            v-for="hit in lastResult.glossary_hits"
            :key="hit"
            type="warning"
            size="small"
            style="margin-left:4px"
          >{{ hit }}</el-tag>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { translateApi, modelsApi } from '../api/index.js'

const inputText = ref('')
const outputText = ref('')
const direction = ref('auto')
const style = ref('formal')
const selectedModelId = ref(null)
const loading = ref(false)
const lastResult = ref(null)
const models = ref([])
const showModelWarning = ref(false)

const sourceLangLabel = computed(() => {
  if (direction.value === 'ja2zh') return '日本語（原文）'
  if (direction.value === 'zh2ja') return '中文（原文）'
  return '原文（自動認識）'
})

const targetLangLabel = computed(() => {
  if (direction.value === 'ja2zh') return '中文（訳文）'
  if (direction.value === 'zh2ja') return '日本語（訳文）'
  return '訳文'
})

const inputPlaceholder = computed(() => {
  if (direction.value === 'ja2zh') return '日本語を入力してください...\n\nCtrl+Enter で翻訳'
  if (direction.value === 'zh2ja') return '中文を入力してください...\n\nCtrl+Enter で翻訳'
  return '中文または日本語を入力してください...\n自動で言語を認識して翻訳します\n\nCtrl+Enter で翻訳'
})

const handleTranslate = async () => {
  if (!inputText.value.trim() || loading.value) return

  loading.value = true
  outputText.value = ''

  try {
    const res = await translateApi.translate({
      text: inputText.value,
      direction: direction.value,
      style: style.value,
      model_id: selectedModelId.value || undefined,
    })
    outputText.value = res.data.translated_text
    lastResult.value = res.data
  } catch (err) {
    ElMessage.error(err.message || '翻訳に失敗しました')
  } finally {
    loading.value = false
  }
}

const swapDirection = () => {
  // 入力と出力を入れ替え
  const tmp = inputText.value
  inputText.value = outputText.value
  outputText.value = tmp
  lastResult.value = null

  if (direction.value === 'zh2ja') {
    direction.value = 'ja2zh'
  } else if (direction.value === 'ja2zh') {
    direction.value = 'zh2ja'
  } else {
    direction.value = 'zh2ja'
  }
}

const clearAll = () => {
  inputText.value = ''
  outputText.value = ''
  lastResult.value = null
}

const pasteFromClipboard = async () => {
  try {
    const text = await navigator.clipboard.readText()
    inputText.value = text
  } catch {
    ElMessage.warning('クリップボードへのアクセスが拒否されました')
  }
}

const copyOutput = async () => {
  if (!outputText.value) return
  try {
    await navigator.clipboard.writeText(outputText.value)
    ElMessage.success('コピーしました')
  } catch {
    ElMessage.error('コピーに失敗しました')
  }
}

onMounted(async () => {
  // セッションストレージから復元（履歴ページからの遷移）
  const savedText = sessionStorage.getItem('workbench_text')
  const savedDirection = sessionStorage.getItem('workbench_direction')
  if (savedText) {
    inputText.value = savedText
    sessionStorage.removeItem('workbench_text')
  }
  if (savedDirection) {
    direction.value = savedDirection
    sessionStorage.removeItem('workbench_direction')
  }

    // モデル一覧を取得
  try {
    const res = await modelsApi.list()
    models.value = res.data
    // デフォルトモデル優先、なければ最初のモデルを自動選択
    const defaultModel = models.value.find((m) => m.is_default) || models.value[0]
    if (defaultModel) {
      selectedModelId.value = defaultModel.id
    }
    // モデルが設定されていない場合は警告を表示
    const healthRes = await fetch('/api/health')
    const health = await healthRes.json()
    showModelWarning.value = !health.model_configured
  } catch {
    // モデル取得に失敗しても続行
  }
})
</script>

<style scoped>
.translate-view {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

/* ─── ツールバー ─── */
.toolbar-card :deep(.el-card__body) {
  padding: 14px 20px;
}

.toolbar {
  display: flex;
  align-items: center;
  gap: 20px;
  flex-wrap: wrap;
}

.toolbar-group {
  display: flex;
  align-items: center;
  gap: 8px;
}

.toolbar-actions {
  margin-left: auto;
  display: flex;
  align-items: center;
  gap: 8px;
}

.group-label {
  font-size: 13px;
  color: #606266;
  white-space: nowrap;
}

.shortcut-hint {
  font-size: 11px;
  opacity: 0.7;
  margin-left: 4px;
}

/* ─── 翻訳エリア ─── */
.translate-area {
  display: flex;
  gap: 0;
  align-items: stretch;
  min-height: 400px;
}

.text-card {
  flex: 1;
  min-width: 0;
}

.text-card :deep(.el-card__body) {
  padding: 0;
  display: flex;
  flex-direction: column;
  height: 100%;
}

.text-card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 10px 14px;
  border-bottom: 1px solid #f0f0f0;
  background: #fafafa;
  border-radius: 4px 4px 0 0;
}

.lang-label {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  font-weight: 600;
  color: #303133;
}

.card-actions {
  display: flex;
  align-items: center;
  gap: 2px;
}

.char-count {
  font-size: 12px;
  color: #c0c4cc;
  margin-right: 4px;
}

.text-input :deep(.el-textarea__inner),
.text-output :deep(.el-textarea__inner) {
  border: none !important;
  border-radius: 0 0 4px 4px !important;
  box-shadow: none !important;
  font-size: 15px;
  line-height: 1.85;
  padding: 16px;
  min-height: 340px !important;
}

.text-output :deep(.el-textarea__inner) {
  background: #fafffd;
}

/* ─── ローディング ─── */
.loading-area {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 340px;
  gap: 14px;
  color: #909399;
}

.spin-icon {
  animation: spin 1.2s linear infinite;
}

.loading-text {
  font-size: 14px;
  color: #909399;
}

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

/* ─── 方向切替ボタン ─── */
.swap-area {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 50px;
  flex-shrink: 0;
}

.swap-btn {
  width: 38px;
  height: 38px;
  border-radius: 50%;
  background: #f5f7fa;
  border: 2px solid #dcdfe6;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  color: #409eff;
  transition: all 0.2s;
}

.swap-btn:hover {
  background: #409eff;
  border-color: #409eff;
  color: #fff;
  transform: rotate(180deg);
}

/* ─── ステータスバー ─── */
.status-bar :deep(.el-card__body) {
  padding: 10px 18px;
}

.status-items {
  display: flex;
  align-items: center;
  gap: 22px;
  flex-wrap: wrap;
}

.status-item {
  display: flex;
  align-items: center;
  gap: 5px;
  font-size: 13px;
  color: #606266;
}
</style>
