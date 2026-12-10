<template>
  <div class="login-page">

    <div class="login-card">

      <p class="welcome">
        Personalized Recommendation
      </p>

      <h1>로그인</h1>

      <p class="subtitle">
        맞춤 상품 추천을 위해 로그인해주세요.
      </p>

      <div class="form-group">

        <label>휴대폰 번호</label>

        <input
          v-model="phone"
          type="text"
          placeholder="휴대폰 번호를 입력하세요"
          @keyup.enter="login"
        />

      </div>

      <p
        v-if="errorMessage"
        class="error"
      >
        {{ errorMessage }}
      </p>

      <button
        class="login-btn"
        @click="login"
        :disabled="loading"
      >

        {{ loading ? "로그인 중..." : "로그인" }}

      </button>

      <div class="register-link">

        아직 회원이 아니신가요?

        <button @click="goRegister">
          회원가입
        </button>

      </div>
    </div>

  </div>
</template>


<script setup>

import { ref } from "vue"

import { useRouter } from "vue-router"

import axios from "axios"


const router = useRouter()


const phone = ref("")

const errorMessage = ref("")

const loading = ref(false)

const goRegister = () => {

  router.push("/register")

}
const login = async () => {

  errorMessage.value = ""

  if (!phone.value.trim()) {

    errorMessage.value =
      "휴대폰 번호를 입력해주세요."

    return
  }


  loading.value = true


  try {

    const response = await axios.post(
      "http://127.0.0.1:8000/api/users/login/",
      {
        phone: phone.value.trim()
      }
    )


    if (response.data.success) {

      const user = response.data.user

      // 현재 로그인한 사용자 저장
      localStorage.setItem(
        "user",
        JSON.stringify(user)
      )

      // 추천 페이지 이동
      router.push("/recommend")

    }

  } catch (error) {

    if (error.response) {

      errorMessage.value =
        error.response.data.message ||
        "로그인에 실패했습니다."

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


.login-page {

  min-height: 100vh;

  display: flex;

  justify-content: center;

  align-items: center;

  background: #f6f7fb;

  padding: 20px;

}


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


.welcome {

  margin: 0 0 8px;

  font-size: 14px;

  color: #777;

  letter-spacing: 0.5px;

}


h1 {

  margin: 0;

  font-size: 36px;

}


.subtitle {

  margin-top: 10px;

  color: #777;

  font-size: 14px;

}


.form-group {

  margin-top: 30px;

}


label {

  display: block;

  margin-bottom: 8px;

  font-size: 14px;

  font-weight: 600;

}


input {

  width: 100%;

  height: 52px;

  padding: 0 16px;

  border: 1px solid #ddd;

  border-radius: 10px;

  font-size: 16px;

  outline: none;

}


input:focus {

  border-color: #222;

}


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


.error {

  margin-top: 12px;

  color: #e53935;

  font-size: 14px;

}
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
