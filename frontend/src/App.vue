<template>
  <div id="app-container">
    <el-container>
      <el-header class="app-header">
        <router-link to="/" class="brand">
          <img src="/logo.png" alt="章鱼图析" class="logo" />
          <span class="brand-name">章鱼图析</span>
        </router-link>
        <p class="subtitle">上传 PDF / Word，自动提取文档中所有图片</p>
      </el-header>
      <el-main>
        <router-view />
      </el-main>
    </el-container>
  </div>
</template>

<script setup>
</script>

<style>
body {
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  background-color: #f5f7fa;
}
a { text-decoration: none; }
.app-header {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 20px 0 4px;
  background: #fff;
  border-bottom: 1px solid #e4e7ed;
  height: auto !important;
}
.brand {
  display: flex;
  align-items: center;
  gap: 10px;
}
.logo {
  width: 42px;
  height: 42px;
}
.brand-name {
  font-size: 26px;
  font-weight: 700;
  color: #303133;
  letter-spacing: 1px;
}
.subtitle {
  margin: 4px 0 0;
  color: #909399;
  font-size: 13px;
}
</style>
