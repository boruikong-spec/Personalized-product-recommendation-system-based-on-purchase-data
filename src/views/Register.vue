```vue
<template>
  <div class="login-page">

    <div class="login-card">

      <p class="welcome">
        Personalized Recommendation
      </p>

      <h1>회원가입</h1>

      <p class="subtitle">
        맞춤 상품 추천을 위해 회원가입해주세요.
      </p>


      <!-- 전화번호 -->
      <div class="form-group">

        <label>전화번호</label>

        <input
          v-model="phone"
          type="text"
          placeholder="전화번호를 입력하세요"
        />

      </div>


      <!-- 이름 -->
      <div class="form-group">

        <label>이름</label>

        <input
          v-model="name"
          type="text"
          placeholder="이름을 입력하세요"
        />

      </div>


      <!-- 성별 -->
      <div class="form-group">

        <label>성별</label>

        <select v-model="gender">

          <option value="">
            성별을 선택해주세요
          </option>

          <option value="male">
            남성
          </option>

          <option value="female">
            여성
          </option>

        </select>

      </div>


      <!-- 나이 -->
      <div class="form-group">

        <label>나이</label>

        <input
          v-model="age"
          type="number"
          placeholder="나이를 입력하세요"
        />

      </div>


      <!-- 错误信息 -->
      <p
        v-if="errorMessage"
        class="error"
      >
        {{ errorMessage }}
      </p>


      <!-- 注册按钮 -->
      <button
        class="login-btn"
        @click="register"
        :disabled="loading"
      >

        {{ loading ? "가입 중..." : "회원가입" }}

      </button>


      <!-- 返回登录 -->
      <div class="register-link">

        이미 회원이신가요?

        <button @click="goLogin">
          로그인
        </button>

      </div>

    </div>

  </div>
</template>


<script setup>

import { ref } from "vue"

import { useRouter } from "vue-router"

import axios from "axios"

import {
  useToast
} from "../composables/useToast"


const router = useRouter()


const {
  success: toastSuccess
} = useToast()


const phone = ref("")

const name = ref("")

const gender = ref("")

const age = ref("")

const errorMessage = ref("")

const loading = ref(false)



// 返回登录
const goLogin = () => {

  router.push("/login")

}



// 注册
const register = async () => {

  errorMessage.value = ""


  // 手机号检查
  if (!phone.value.trim()) {

    errorMessage.value =
      "전화번호를 입력해주세요."

    return

  }


  // 姓名检查
  if (!name.value.trim()) {

    errorMessage.value =
      "이름을 입력해주세요."

    return

  }


  // 性别检查
  if (!gender.value) {

    errorMessage.value =
      "성별을 선택해주세요."

    return

  }


  // 年龄检查
  if (!age.value) {

    errorMessage.value =
      "나이를 입력해주세요."

    return

  }


  loading.value = true


  try {

    const response = await axios.post(
      "http://127.0.0.1:8000/api/users/register/",
      {
        phone: phone.value.trim(),
        name: name.value.trim(),
        gender: gender.value,
        age: Number(age.value)
      }
    )


    if (response.data.success) {

      // toast 挂在 App 层,跳转登录页后仍然可见
      toastSuccess("회원가입이 완료되었습니다.")

      router.push("/login")

    }

  } catch (error) {

    if (error.response) {

      errorMessage.value =
        error.response.data.message ||
        "회원가입에 실패했습니다."

    } else {

      errorMessage.value =
        "서버에 연결할 수 없습니다."

    }

  } finally {

    loading.value = false

  }

}

</script>


<style scoped>

* {
  box-sizing: border-box;
}


/* 页面 */

.login-page {

  min-height: 100vh;

  display: flex;

  justify-content: center;

  align-items: center;

  background: #f6f7fb;

  padding: 20px;

}


/* 卡片 */

.login-card {

  width: 100%;

  max-width: 480px;

  background: white;

  padding: 50px;

  border-radius: 20px;

  border: 1px solid #e8e8e8;

  box-shadow:
    0 10px 30px
    rgba(0, 0, 0, 0.06);

}


/* 顶部文字 */

.welcome {

  margin: 0 0 8px;

  font-size: 14px;

  color: #777;

  letter-spacing: 0.5px;

}


/* 标题 */

h1 {

  margin: 0;

  font-size: 36px;

}


/* 副标题 */

.subtitle {

  margin-top: 10px;

  color: #777;

  font-size: 14px;

}


/* 表单 */

.form-group {

  margin-top: 22px;

}


label {

  display: block;

  margin-bottom: 8px;

  font-size: 14px;

  font-weight: 600;

}


/* 输入框 */

input,
select {

  width: 100%;

  height: 52px;

  padding: 0 16px;

  border: 1px solid #ddd;

  border-radius: 10px;

  background: white;

  font-size: 16px;

  outline: none;

}


input:focus,
select:focus {

  border-color: #222;

}


/* 注册按钮 */

.login-btn {

  width: 100%;

  height: 52px;

  margin-top: 22px;

  border: none;

  border-radius: 10px;

  background: #222;

  color: white;

  font-size: 16px;

  cursor: pointer;

}


.login-btn:hover {

  opacity: 0.85;

}


.login-btn:disabled {

  opacity: 0.5;

  cursor: not-allowed;

}


/* 错误 */

.error {

  margin-top: 12px;

  color: #e53935;

  font-size: 14px;

}


/* 登录入口 */

.register-link {

  margin-top: 24px;

  text-align: center;

  color: #777;

  font-size: 14px;

}


.register-link button {

  margin-left: 5px;

  border: none;

  background: none;

  color: #222;

  font-weight: 700;

  cursor: pointer;

}


.register-link button:hover {

  text-decoration: underline;

}

</style>
```
