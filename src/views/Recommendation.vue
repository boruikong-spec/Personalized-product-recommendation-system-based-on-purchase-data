<template>
  <div class="page">

    <!-- 顶部 -->
    <header class="header">
      <div>
        <p class="welcome">Personalized Recommendation</p>
        <h1>맞춤 추천 상품</h1>

        <p class="recommend-count">
         고객님을 위한 추천 상품 TOP 5
        </p>

        <p class="subtitle">
          고객님의 구매 기록을 분석하여 맞춤 상품을 추천합니다.
        </p>

        <p class="user-greeting">
          👋 {{ userName }}님
        </p>
      </div>

      <div class="header-buttons">

        <button
          class="logout-btn"
          @click="logout"
        >
          로그아웃
        </button>

        <button
          class="purchase-page-btn"
          @click="goPurchase"
        >
  상품 구매
</button>

        </div>
    </header>


    <!-- 加载中 -->
    <div
      v-if="loading"
      class="state-box"
    >
      ⏳ 추천 상품을 불러오는 중...
    </div>


    <!-- 服务器连接失败 -->
    <div
      v-else-if="loadError"
      class="state-box state-error"
    >

      <p>
        ⚠️ 서버에 연결할 수 없습니다.
      </p>

      <button
        class="retry-btn"
        @click="loadRecommendations"
      >
        ↻ 다시 시도
      </button>

    </div>


    <!-- 推荐商品 -->
    <main
      v-else
      class="product-list"
    >

      <div
        v-for="(product, index) in products"
        :key="product.id"
        class="product-card"
      >

        <!-- 排名 -->
        <div class="rank">
          <span v-if="index === 0">🥇</span>
          <span v-else-if="index === 1">🥈</span>
          <span v-else-if="index === 2">🥉</span>
          <span v-else>#{{ index + 1 }}</span>
        </div>

          <!-- 商品图片 -->
        <div class="product-image">
            <img
                :src="`/images/${product.id}.png`"
                :alt="product.name"
            />
        </div>


        <!-- 商品信息 -->
        <div class="product-info">

          <div class="product-header">

            <div>
              <h2>{{ product.name }}</h2>

              <p class="brand">
                {{ product.brand }}
              </p>

              <p class="purchase-count">
                🛍 내 구매 {{ product.purchase_count }}회
              </p>
            </div>

            <div class="score">
              <span>⭐</span>
              추천도 {{ product.recommendation_percent }}%
          </div>

          </div>


          <!-- 价格 -->
          <div class="price">
            {{ formatPrice(product.price) }} 원
          </div>


          <!-- 推荐理由 -->
          <div class="reason-box">

            <div class="reason-title">
              💡 추천 이유
            </div>

            <div class="reason-tags">

              <span
                v-for="(reason, i) in splitReasons(product.reason)"
                :key="i"
                class="reason-tag"
              >
                {{ reason }}
              </span>

            </div>

          </div>


          <!-- 促销 -->
          <div
            v-if="product.promotion"
            class="promotion"
          >

            <div class="promotion-title">
              🔥 현재 프로모션
            </div>

            <div class="promotion-content">

              <strong>
                {{ product.promotion.title }}
              </strong>

              <span>
                {{ product.promotion.discount_rate }}% 할인
              </span>

            </div>

          </div>


          <!-- 数量 + 购买 -->
          <div class="buy-section">

            <div class="quantity-control">

              <button
                @click="decreaseQuantity(product)"
                :disabled="getQuantity(product.id) === 0"
              >
                −
              </button>

              <span>
                {{ getQuantity(product.id) }}
              </span>

              <button
                @click="increaseQuantity(product)"
              >
                +
              </button>

            </div>

            <button
              class="purchase-btn"
              @click="addToCart(product)"
              :disabled="getQuantity(product.id) === 0"
            >
              🛒 장바구니
            </button>

          </div>


          <!-- 错误 -->
          <p
            v-if="errorId === product.id"
            class="error"
          >
            {{ errorMessage }}
          </p>

        </div>

      </div>

    </main>


    <!-- 右侧:查看购物车 + 一键结算(与购买页共享数据) -->
    <div class="cart-widget">

      <!-- 查看购物车清单 -->
      <button
        class="cart-toggle-btn"
        @click="cartOpen = !cartOpen"
      >
        <span class="cart-toggle-icon">
          🛒
        </span>

        <span>
          장바구니
        </span>

        <span
          v-if="cartItems.length > 0"
          class="cart-badge"
        >
          {{ cartItems.length }}
        </span>

      </button>


      <!-- 一键结算购物车 -->
      <button
        class="cart-buy-btn"
        :disabled="bulkBuying || cartItems.length === 0"
        @click="buyAll"
      >
        <span class="cart-buy-icon">
          💳
        </span>

        <span>
          {{ bulkBuying ? "구매 중..." : "모두 구매" }}
        </span>

        <span class="cart-buy-price">
          {{ formatPrice(cartTotalPrice) }} 원
        </span>

      </button>


      <!-- 购物车清单(简单信息) -->
      <div
        v-if="cartOpen"
        class="cart-panel"
      >

        <div class="cart-panel-title">

          <span>
            장바구니
          </span>

          <span
            v-if="cartItems.length > 0"
            class="cart-panel-sub"
          >
            {{ cartItems.length }}종 / {{ cartTotalQuantity }}개
          </span>

        </div>


        <div
          v-if="cartItems.length === 0"
          class="cart-empty"
        >
          장바구니가 비었습니다.
        </div>


        <ul
          v-else
          class="cart-item-list"
        >

          <li
            v-for="item in cartItems"
            :key="item.id"
            class="cart-item"
          >

            <span class="cart-item-name">
              {{ item.name }}
            </span>

            <span class="cart-item-control">

              <button
                @click="changeCartQuantity(item.id, -1)"
              >
                −
              </button>

              <span>
                {{ item.quantity }}
              </span>

              <button
                @click="changeCartQuantity(item.id, 1)"
              >
                +
              </button>

            </span>

          </li>

        </ul>


        <div
          v-if="cartItems.length > 0"
          class="cart-total"
        >

          <span>
            합계
          </span>

          <strong>
            {{ formatPrice(cartTotalPrice) }} 원
          </strong>

        </div>

      </div>

    </div>

  </div>
</template>


<script setup>

import {
  ref,
  computed,
  onMounted
} from "vue"

import {
  useRouter
} from "vue-router"

import axios from "axios"

import {
  useToast
} from "../composables/useToast"


const router = useRouter()


const {
  success: toastSuccess
} = useToast()


const products = ref([])


// 每个商品的购买数量
const quantities = ref({})

// 用户名(header 问候)
const userName = ref("")


// 加载 / 服务器连接失败状态
const loading = ref(true)

const loadError = ref(false)


const errorId = ref(null)

const errorMessage = ref("")


// 所有商品(购物车清单需要显示名称/价格)
const allProducts = ref([])


// 购物车(与购买页共享同一份 localStorage 数据)
const cartOpen = ref(false)

const cartItems = ref([])


// 一键结算中
const bulkBuying = ref(false)


// 购物车合计
const cartTotalQuantity = computed(() => {

  return cartItems.value.reduce(
    (total, item) => total + item.quantity,
    0
  )

})


const cartTotalPrice = computed(() => {

  return cartItems.value.reduce(
    (total, item) =>
      total + Number(item.price) * item.quantity,
    0
  )

})


// 读取购物车内容
const loadCart = () => {

  const userData = localStorage.getItem("user")

  if (!userData) {
    return
  }

  const user = JSON.parse(userData)

  let cart = {}

  try {
    cart = JSON.parse(
      localStorage.getItem(`cart_${user.id}`) || "{}"
    )
  } catch (error) {
    cart = {}
  }

  cartItems.value = allProducts.value
    .filter(product => (cart[product.id] || 0) > 0)
    .map(product => ({

      id: product.id,
      name: product.name,
      price: product.price,
      quantity: cart[product.id]

    }))

}


// 获取所有商品(仅为购物车清单服务)
const loadAllProducts = async () => {

  try {

    const response = await axios.get(
      "http://127.0.0.1:8000/api/products/"
    )

    allProducts.value = response.data

    loadCart()

  } catch (error) {

    console.log(error)

  }

}


// 获取当前用户
const getCurrentUser = () => {

  const userData = localStorage.getItem("user")

  if (!userData) {
    router.push("/login")
    return null
  }

  return JSON.parse(userData)

}


// 获取数量
const getQuantity = (productId) => {
  return quantities.value[productId] || 0
}


// 增加数量
const increaseQuantity = (product) => {
  quantities.value[product.id] = getQuantity(product.id) + 1
}


// 减少数量
const decreaseQuantity = (product) => {

  const current = getQuantity(product.id)

  if (current > 0) {
    quantities.value[product.id] = current - 1
  }

}


// 加入购物车(留在当前页继续选购,
// 结算去购买页"모두 구매"完成)
const addToCart = (product) => {

  errorId.value = null
  errorMessage.value = ""


  const user = getCurrentUser()

  if (!user) {
    return
  }


  const quantity = getQuantity(product.id)


  if (quantity <= 0) {
    errorId.value = product.id
    errorMessage.value = "구매 수량을 선택해주세요."
    return
  }


  // 数量合并进该用户的购物车(localStorage 持久化,
  // 与购买页的购物车是同一份)
  const cartKey = `cart_${user.id}`

  let cart = {}

  try {
    cart = JSON.parse(
      localStorage.getItem(cartKey) || "{}"
    )
  } catch (error) {
    cart = {}
  }

  cart[product.id] =
    (cart[product.id] || 0) + quantity

  localStorage.setItem(
    cartKey,
    JSON.stringify(cart)
  )


  quantities.value[product.id] = 0

  // 刷新购物车角标和面板
  loadCart()

  toastSuccess("장바구니에 추가되었습니다.")

}


// 面板里直接加减购物车数量(减到 0 = 移除该商品)
const changeCartQuantity = (productId, change) => {

  const userData = localStorage.getItem("user")

  if (!userData) {
    return
  }

  const user = JSON.parse(userData)

  const cartKey = `cart_${user.id}`

  let cart = {}

  try {
    cart = JSON.parse(
      localStorage.getItem(cartKey) || "{}"
    )
  } catch (error) {
    cart = {}
  }

  const next = (cart[productId] || 0) + change

  if (next <= 0) {
    delete cart[productId]
  } else {
    cart[productId] = next
  }

  localStorage.setItem(
    cartKey,
    JSON.stringify(cart)
  )

  // 刷新面板显示
  loadCart()

}

// 一键结算购物车(与购买页"모두 구매"同一逻辑)
const buyAll = async () => {

  const user = getCurrentUser()

  if (!user) {
    return
  }


  const items = cartItems.value

  if (items.length === 0) {
    return
  }


  bulkBuying.value = true

  try {

    // 逐个提交购买记录
    for (const item of items) {

      const total =
        Number(item.price) * item.quantity

      await axios.post(
        "http://127.0.0.1:8000/api/orders/",
        {
          user: user.id,
          product: item.id,
          quantity: item.quantity,
          total_price: total.toFixed(2)
        }
      )

    }


    // 清空购物车
    localStorage.setItem(
      `cart_${user.id}`,
      JSON.stringify({})
    )

    loadCart()

    toastSuccess(
      `상품 ${items.length}종의 구매가 완료되었습니다.`
    )


    // 购买会影响推荐结果,重新加载
    await loadRecommendations()

  } catch (error) {

    console.log(error)

    toastError(
      "구매에 실패했습니다. 다시 시도해주세요."
    )

  } finally {

    bulkBuying.value = false

  }

}


const logout = () => {

  localStorage.removeItem("user")

  router.push("/login")

}

const loadRecommendations = async () => {

  loading.value = true

  loadError.value = false

  try {

    const userData = localStorage.getItem("user")

    if (!userData) {
      router.push("/login")
      return
    }

    const user = JSON.parse(userData)

    const response = await axios.get(
      `http://127.0.0.1:8000/api/recommend/${user.id}/`
    )

    products.value = response.data

  } catch (error) {

    console.log(error)

    loadError.value = true

  } finally {

    loading.value = false

  }

}


const formatPrice = (price) => {

  return Number(price).toLocaleString("ko-KR")

}


const splitReasons = (reason) => {

  if (!reason) {
    return []
  }

  return reason.split(" / ")

}

const goPurchase = () => {

  router.push("/purchase")

}

onMounted(() => {

  const userData = localStorage.getItem("user")

  if (!userData) {
    router.push("/login")
    return
  }

  const user = JSON.parse(userData)

  userName.value = user.name || ""

  loadRecommendations()

  loadAllProducts()

})

</script>


<style scoped>

* {
  box-sizing: border-box;
}


.page {

  min-height: 100vh;

  background: #f6f7fb;

  padding: 40px 20px 60px;

}


.header {

  max-width: 1000px;

  margin: 0 auto 35px;

  display: flex;

  justify-content: space-between;

  align-items: flex-end;

}

.recommend-count {

  margin: 8px 0 0;

  font-size: 16px;

  font-weight: 600;

  color: #555;

}

.welcome {

  margin: 0 0 8px;

  font-size: 14px;

  color: #777;

  letter-spacing: 0.5px;

}


.header h1 {

  margin: 0;

  font-size: 34px;

  font-weight: 700;

}


.subtitle {

  margin-top: 10px;

  color: #777;

  font-size: 15px;

}


.user-greeting {

  margin-top: 10px;

  font-size: 14px;

  font-weight: 600;

  color: #555;

}


/* 加载中 / 服务器连接失败 */

.state-box {

  max-width: 1000px;

  margin: 0 auto;

  padding: 70px 20px;

  background: white;

  border-radius: 16px;

  border: 1px solid #e8e8e8;

  text-align: center;

  color: #888;

  font-size: 15px;

}


.state-box.state-error p {

  margin: 0 0 15px;

  color: #c62828;

  font-weight: 600;

}


.retry-btn {

  border: none;

  padding: 10px 18px;

  border-radius: 9px;

  background: #222;

  color: white;

  font-size: 14px;

  cursor: pointer;

}


.retry-btn:hover {

  opacity: 0.85;

}


.product-list {

  max-width: 1000px;

  margin: 0 auto;

  display: grid;

  grid-template-columns: repeat(2, 1fr);

  gap: 20px;

}


.product-card {

  position: relative;

  background: white;

  border-radius: 16px;

  padding: 24px;

  border: 1px solid #e8e8e8;

  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.04);

  transition: transform 0.2s, box-shadow 0.2s;

}


.product-card:hover {

  transform: translateY(-3px);

  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.08);

}


.rank {

  position: absolute;

  top: 20px;

  left: 20px;

  font-size: 15px;

  font-weight: 600;

}


.product-image {
  width: 100%;
  height: 180px;

  display: flex;
  justify-content: center;
  align-items: center;

  margin-bottom: 15px;

  background: #f8f8f8;
  border-radius: 12px;

  overflow: hidden;
}

.product-image img {
  width: 100%;
  height: 100%;

  object-fit: contain;

  display: block;
}

.product-info {
  padding-top: 25px;
}


.product-header {

  display: flex;

  justify-content: space-between;

  align-items: flex-start;

  gap: 15px;

}


.product-header h2 {

  margin: 0;

  font-size: 22px;

}


.brand {

  margin: 7px 0 0;

  color: #888;

  font-size: 14px;

}


.purchase-count {

  margin: 4px 0 0;

  color: #aaa;

  font-size: 12px;

}


/* 数量 + 购买 */

.buy-section {

  margin-top: 18px;

  display: flex;

  align-items: center;

  justify-content: space-between;

  gap: 12px;

}


.quantity-control {

  display: flex;

  align-items: center;

  gap: 12px;

}


.quantity-control button {

  width: 32px;

  height: 32px;

  border: 1px solid #ddd;

  border-radius: 8px;

  background: white;

  font-size: 18px;

  cursor: pointer;

}


.quantity-control button:hover {

  background: #f5f5f5;

}


.quantity-control button:disabled {

  opacity: 0.4;

  cursor: not-allowed;

}


.quantity-control span {

  min-width: 22px;

  text-align: center;

  font-size: 14px;

  font-weight: 600;

}


.purchase-btn {

  flex: 1;

  height: 42px;

  border: none;

  border-radius: 9px;

  background: #222;

  color: white;

  font-size: 14px;

  cursor: pointer;

}


.purchase-btn:hover {

  opacity: 0.85;

}


.purchase-btn:disabled {

  opacity: 0.45;

  cursor: not-allowed;

}


.error {

  margin-top: 10px;

  color: #e53935;

  font-size: 13px;

  text-align: center;

}


.score {

  background: #fff4cc;

  color: #8a6800;

  padding: 7px 11px;

  border-radius: 8px;

  font-weight: 700;

  white-space: nowrap;

}


.price {

  margin-top: 18px;

  font-size: 22px;

  font-weight: 700;

}


.reason-box {

  margin-top: 20px;

  padding: 15px;

  background: #f7f8fa;

  border-radius: 12px;

}


.reason-title {

  font-weight: 700;

  margin-bottom: 10px;

}


.reason-tags {

  display: flex;

  flex-wrap: wrap;

  gap: 7px;

  margin-top: 5px;

}


.reason-tag {

  display: inline-block;

  padding: 7px 11px;

  background: white;

  border: 1px solid #e3e5e8;

  border-radius: 20px;

  font-size: 13px;

  line-height: 1.4;

  color: #555;

  white-space: nowrap;

}


.promotion {

  margin-top: 15px;

  padding: 15px;

  border-radius: 12px;

  background: #fff4e8;

  border: 1px solid #ffd8ad;

}


.promotion-title {

  font-weight: 700;

  margin-bottom: 10px;

}


.promotion-content {

  display: flex;

  justify-content: space-between;

  align-items: center;

}


.promotion-content span {

  background: #ff7a00;

  color: white;

  padding: 5px 9px;

  border-radius: 7px;

  font-size: 13px;

  font-weight: 700;

}


@media (max-width: 700px) {

  .page {

    padding: 25px 15px;

  }


  .header {

    align-items: flex-start;

    gap: 20px;

    flex-direction: column;

  }


  .header h1 {

    font-size: 28px;

  }


  .product-list {

    grid-template-columns: 1fr;

  }


  .product-header h2 {

    font-size: 19px;

  }

}
.header-buttons {

  display: flex;

  gap: 10px;

}


.logout-btn {

  border: none;

  padding: 11px 18px;

  border-radius: 10px;

  background: #eee;

  color: #333;

  cursor: pointer;

  font-size: 14px;

}


.logout-btn:hover {

  background: #ddd;

}


/* 右侧:查看购物车 + 一键结算 */

.cart-widget {

  position: fixed;

  right: 25px;

  top: 50%;

  transform: translateY(-50%);

  display: flex;

  flex-direction: column;

  gap: 12px;

  z-index: 1000;

}


/* 查看购物车按钮 */

.cart-toggle-btn {

  display: flex;

  flex-direction: column;

  align-items: center;

  gap: 6px;

  min-width: 90px;

  padding: 15px 12px;

  border: none;

  border-radius: 16px;

  background: #222;

  color: white;

  font-size: 14px;

  font-weight: 600;

  cursor: pointer;

  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2);

  transition: opacity 0.2s;

}


.cart-toggle-btn:hover {

  opacity: 0.85;

}


.cart-toggle-icon {

  font-size: 20px;

  line-height: 1;

}


.cart-badge {

  min-width: 22px;

  height: 22px;

  padding: 0 7px;

  border-radius: 11px;

  background: white;

  color: #222;

  font-size: 12px;

  display: flex;

  align-items: center;

  justify-content: center;

}


/* 一键结算按钮 */

.cart-buy-btn {

  display: flex;

  flex-direction: column;

  align-items: center;

  gap: 6px;

  min-width: 90px;

  padding: 15px 12px;

  border: none;

  border-radius: 16px;

  background: #222;

  color: white;

  font-size: 14px;

  font-weight: 600;

  cursor: pointer;

  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2);

  transition: opacity 0.2s;

}


.cart-buy-btn:hover {

  opacity: 0.85;

}


.cart-buy-btn:disabled {

  opacity: 0.45;

  cursor: not-allowed;

}


.cart-buy-icon {

  font-size: 20px;

  line-height: 1;

}


.cart-buy-price {

  font-size: 13px;

  font-weight: 700;

  color: #ffd54f;

  white-space: nowrap;

}


/* 购物车清单面板(按钮左侧弹出) */

.cart-panel {

  position: fixed;

  right: 125px;

  top: 50%;

  transform: translateY(-50%);

  width: 270px;

  background: white;

  border: 1px solid #e8e8e8;

  border-radius: 14px;

  box-shadow: 0 8px 30px rgba(0, 0, 0, 0.15);

  padding: 16px;

  z-index: 1000;

}


.cart-panel-title {

  display: flex;

  justify-content: space-between;

  align-items: center;

  margin-bottom: 10px;

  font-size: 15px;

  font-weight: 700;

}


.cart-panel-sub {

  color: #999;

  font-size: 12px;

  font-weight: 500;

}


.cart-empty {

  padding: 14px 0;

  color: #999;

  font-size: 13px;

  text-align: center;

}


.cart-item-list {

  list-style: none;

  margin: 0;

  padding: 0;

  max-height: 220px;

  overflow-y: auto;

}


.cart-item {

  display: flex;

  justify-content: space-between;

  gap: 10px;

  padding: 7px 0;

  border-bottom: 1px solid #f2f2f2;

  font-size: 13px;

}


.cart-item:last-child {

  border-bottom: none;

}


.cart-item-name {

  overflow: hidden;

  text-overflow: ellipsis;

  white-space: nowrap;

}


/* 面板里的数量步进器(减到 0 移除) */

.cart-item-control {

  display: flex;

  align-items: center;

  gap: 7px;

  white-space: nowrap;

}


.cart-item-control button {

  width: 22px;

  height: 22px;

  border: 1px solid #ddd;

  border-radius: 6px;

  background: white;

  font-size: 13px;

  cursor: pointer;

  display: flex;

  align-items: center;

  justify-content: center;

}


.cart-item-control button:hover {

  background: #f5f5f5;

}


.cart-item-control span {

  min-width: 16px;

  text-align: center;

  font-size: 13px;

  font-weight: 600;

}


.cart-total {

  display: flex;

  justify-content: space-between;

  align-items: center;

  padding-top: 10px;

  margin-top: 4px;

  border-top: 1px solid #eee;

  font-size: 13px;

  color: #777;

}


.cart-total strong {

  color: #222;

  font-size: 15px;

}


@media (max-width: 700px) {

  .cart-widget {

    right: 12px;

  }


  .cart-toggle-btn,
  .cart-buy-btn {

    min-width: 72px;

    padding: 12px 8px;

    font-size: 12px;

  }


  .cart-toggle-icon,
  .cart-buy-icon {

    font-size: 17px;

  }


  .cart-buy-price {

    font-size: 11px;

  }


  .cart-panel {

    right: 12px;

    left: 12px;

    width: auto;

    top: auto;

    bottom: 90px;

    transform: none;

  }

}
</style>
