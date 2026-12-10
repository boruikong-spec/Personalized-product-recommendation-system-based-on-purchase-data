import { ref } from "vue"


// 全局共享的 toast 列表(模块级单例,
// 所有组件引用同一份数据)
const toasts = ref([])

let nextId = 0


export function useToast() {

  const pushToast = (
    message,
    type = "success",
    duration = 2600
  ) => {

    const id = ++nextId

    toasts.value.push({
      id,
      message,
      type
    })

    // 到时自动消失
    setTimeout(() => {

      toasts.value = toasts.value.filter(
        toast => toast.id !== id
      )

    }, duration)

  }


  const success = (message) => {
    pushToast(message, "success")
  }


  const error = (message) => {
    pushToast(message, "error", 3200)
  }


  return {
    toasts,
    success,
    error
  }

}
