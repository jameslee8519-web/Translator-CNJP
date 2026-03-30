<template>
  <el-container class="app-container">
    <!-- サイドバー -->
    <el-aside :width="collapsed ? '64px' : '210px'" class="aside">
      <div class="logo-area">
        <el-icon size="26" color="#409EFF"><Document /></el-icon>
        <span v-if="!collapsed" class="logo-text">CNJP Translator</span>
      </div>

      <el-menu
        :default-active="$route.path"
        :collapse="collapsed"
        :collapse-transition="false"
        router
        class="side-menu"
      >
        <el-menu-item index="/translate">
          <el-icon><ChatDotRound /></el-icon>
          <template #title>翻訳ワークベンチ</template>
        </el-menu-item>
        <el-menu-item index="/history">
          <el-icon><Timer /></el-icon>
          <template #title>翻訳履歴</template>
        </el-menu-item>
        <el-menu-item index="/glossary">
          <el-icon><Collection /></el-icon>
          <template #title>術語ライブラリ</template>
        </el-menu-item>
        <el-menu-item index="/models">
          <el-icon><Setting /></el-icon>
          <template #title>モデル設定</template>
        </el-menu-item>
      </el-menu>

      <div class="collapse-btn" @click="collapsed = !collapsed">
        <el-icon><ArrowLeft v-if="!collapsed" /><ArrowRight v-else /></el-icon>
      </div>
    </el-aside>

    <!-- メインコンテンツ -->
    <el-container class="main-container">
      <el-header class="app-header">
        <div class="header-title">{{ pageTitle }}</div>
        <div class="header-right">
          <el-tag type="success" size="small" effect="plain">AI翻訳システム v1.0</el-tag>
        </div>
      </el-header>

      <el-main class="app-main">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()
const collapsed = ref(false)

const pageTitle = computed(() => {
  const titles = {
    '/translate': '翻訳ワークベンチ',
    '/history': '翻訳履歴',
    '/glossary': '術語ライブラリ',
    '/models': 'モデル設定',
  }
  return titles[route.path] || 'CNJP Translator'
})
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC',
    'Hiragino Sans GB', 'Microsoft YaHei', 'Noto Sans JP', sans-serif;
  background: #f0f2f5;
}

.app-container {
  height: 100vh;
  overflow: hidden;
}

.aside {
  background: #001529;
  transition: width 0.25s ease;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  flex-shrink: 0;
}

.logo-area {
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
  padding: 0 16px;
  overflow: hidden;
  flex-shrink: 0;
}

.logo-text {
  color: #fff;
  font-size: 15px;
  font-weight: 700;
  white-space: nowrap;
  letter-spacing: 0.5px;
}

.side-menu {
  flex: 1;
  border-right: none !important;
  background: transparent !important;
  --el-menu-bg-color: transparent;
  --el-menu-text-color: rgba(255, 255, 255, 0.65);
  --el-menu-active-color: #fff;
  --el-menu-hover-bg-color: rgba(255, 255, 255, 0.08);
  overflow-y: auto;
  overflow-x: hidden;
}

.side-menu .el-menu-item.is-active {
  background-color: #409eff !important;
  color: #fff !important;
}

.side-menu .el-menu-item:hover {
  color: #fff !important;
}

.collapse-btn {
  height: 48px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  color: rgba(255, 255, 255, 0.45);
  border-top: 1px solid rgba(255, 255, 255, 0.08);
  transition: color 0.2s;
  flex-shrink: 0;
}

.collapse-btn:hover {
  color: #fff;
}

.main-container {
  flex: 1;
  min-width: 0;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.app-header {
  background: #fff;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
  height: 60px !important;
  box-shadow: 0 1px 4px rgba(0, 21, 41, 0.08);
  flex-shrink: 0;
}

.header-title {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 12px;
}

.app-main {
  background: #f0f2f5;
  overflow-y: auto;
  padding: 20px;
  flex: 1;
}
</style>
