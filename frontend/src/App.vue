<script setup lang="ts">
import { useAuthStore } from '@/stores/auth'
import { useRouter, useRoute } from 'vue-router'
import { computed } from 'vue'

const auth = useAuthStore()
const router = useRouter()
const route = useRoute()

const isLoginPage = computed(() => route.path === '/login' || route.path === '/register')

function logout() {
  auth.logout()
  router.push('/login')
}
</script>

<template>
  <el-container class="app-container">
    <!-- 导航栏（登录/注册页面不显示） -->
    <el-header v-if="!isLoginPage" class="app-header">
      <div class="header-left">
        <span class="logo" @click="router.push('/')">📚 课程资料分享平台</span>
      </div>
      <div class="header-right">
        <el-button text @click="router.push('/')">资料列表</el-button>
        <el-button v-if="auth.isLoggedIn" text @click="router.push('/upload')">上传资料</el-button>
        <el-button v-if="auth.isAdmin" text @click="router.push('/admin')">管理后台</el-button>
        <template v-if="auth.isLoggedIn">
          <span class="user-info">👤 {{ auth.user?.username }}</span>
          <el-button text type="danger" @click="logout">退出</el-button>
        </template>
        <template v-else>
          <el-button text @click="router.push('/login')">登录</el-button>
          <el-button text @click="router.push('/register')">注册</el-button>
        </template>
      </div>
    </el-header>

    <!-- 主体 -->
    <el-main class="app-main">
      <router-view />
    </el-main>
  </el-container>
</template>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: 'Helvetica Neue', Helvetica, 'PingFang SC', 'Microsoft YaHei', sans-serif;
  background: #f5f7fa;
}

.app-container {
  min-height: 100vh;
}

.app-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: #fff;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  padding: 0 24px;
  position: sticky;
  top: 0;
  z-index: 100;
}

.header-left .logo {
  font-size: 18px;
  font-weight: 700;
  color: #409eff;
  cursor: pointer;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 4px;
}

.user-info {
  margin: 0 8px;
  color: #606266;
}

.app-main {
  max-width: 1200px;
  margin: 24px auto;
  padding: 0 16px;
}
</style>
