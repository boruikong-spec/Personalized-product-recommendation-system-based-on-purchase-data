<template>

  <div class="toast-container">

    <TransitionGroup name="toast">

      <div
        v-for="toast in toasts"
        :key="toast.id"
        class="toast"
        :class="toast.type"
      >

        <span class="toast-icon">
          {{ toast.type === "error" ? "⚠️" : "✅" }}
        </span>

        <span>
          {{ toast.message }}
        </span>

      </div>

    </TransitionGroup>

  </div>

</template>


<script setup>

import {
  useToast
} from "../composables/useToast"


const {
  toasts
} = useToast()

</script>


<style scoped>

.toast-container {
  position: fixed;
  bottom: 30px;
  left: 50%;
  transform: translateX(-50%);
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  z-index: 2000;
  /* 提示不阻挡页面点击 */
  pointer-events: none;
}


.toast {
  display: flex;
  align-items: center;
  gap: 9px;
  padding: 12px 18px;
  border-radius: 10px;
  background: #222;
  color: white;
  font-size: 14px;
  white-space: nowrap;
  box-shadow:
    0 6px 20px
    rgba(0, 0, 0, 0.25);
}


.toast.error {
  background: #c62828;
}


.toast-icon {
  font-size: 15px;
  line-height: 1;
}


.toast-enter-active,
.toast-leave-active {
  transition:
    opacity 0.25s ease,
    transform 0.25s ease;
}


.toast-enter-from,
.toast-leave-to {
  opacity: 0;
  transform: translateY(12px);
}

</style>
