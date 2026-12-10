<template>
  <div class="page">

    <header class="header">
      <div>
        <p class="welcome">Personalized Recommendation</p>
        <h1>상품 구매</h1>
        <p class="subtitle">상품을 선택하고 구매해주세요.</p>
        <p class="user-greeting">👋 {{ userName }}님</p>
      </div>

      <div class="header-buttons">
        <button class="recommend-btn" @click="goRecommendation">
          맞춤 추천
        </button>

        <button class="logout-btn" @click="logout">
          로그아웃
        </button>
      </div>
    </header>


    <!-- 加载中 -->
    <div
      v-if="initialLoading"
      class="state-box"
    >
      ⏳ 상품을 불러오는 중...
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
        @click="initialLoad"
      >
        ↻ 다시 시도
      </button>

    </div>


    <template v-else>

    <!-- 搜索 + 分类筛选 -->
    <div class="toolbar">

      <div class="search-box">

        <span class="search-icon">
          🔍
        </span>

        <input
          v-model="searchText"
          type="text"
          placeholder="상품명 또는 브랜드로 검색하세요"
        />

        <button
          v-if="searchText"
          class="search-clear-btn"
          @click="searchText = ''"
        >
          ✕
        </button>

      </div>

      <div class="category-tabs">

        <button
          v-for="category in categoryTabs"
          :key="category.key"
          class="category-tab"
          :class="{
            active: selectedCategory === category.key
          }"
          @click="selectedCategory = category.key"
        >
          {{ category.label }}
        </button>

      </div>

    </div>


    <!-- 没有搜索结果 -->
    <div
      v-if="filteredProducts.length === 0"
      class="empty-products"
    >
      검색 결과가 없습니다.
    </div>


    <!-- 商品列表（按类别分组） -->
    <main
      v-else
      class="product-area"
    >

      <section
        v-for="group in groupedProducts"
        :key="group.key"
        class="category-section"
      >

        <div class="category-title">

          <h2>
            {{ group.label }}
          </h2>

          <span class="category-count">
            {{ group.products.length }}개
          </span>

        </div>

        <div class="product-list">

          <div
            v-for="product in group.products"
            :key="product.id"
            class="product-card"
          >

            <!-- TOP 5 推荐徽章 -->
            <span
              v-if="productIsTop5[product.id]"
              class="top5-badge"
            >
              🏆 TOP 5
            </span>

            <div class="product-image">
          <img
            :src="`/images/${product.id}.png`"
            :alt="product.name"
          />
        </div>


        <div class="product-info">

          <h2>{{ product.name }}</h2>

          <p class="brand">
            {{ product.brand }}
          </p>

          <p class="purchase-count">
            🛍 내 구매 {{ productPurchaseCounts[product.id] || 0 }}회
          </p>

          <div class="price">
            {{ formatPrice(product.price) }} 원
          </div>


          <!-- 推荐理由 -->
          <div
            v-if="productReasons[product.id]"
            class="reason-box"
          >

            <div class="reason-title">
              💡 추천 이유
            </div>

            <div class="reason-tags">

              <span
                v-for="(reason, index) in splitReasons(productReasons[product.id])"
                :key="index"
                class="reason-tag"
              >
                {{ reason }}
              </span>

            </div>

          </div>


          <!-- 数量 -->
          <div class="quantity-section">

            <span class="quantity-label">
              수량
            </span>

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

          </div>


          <!-- 商品小计 -->
          <div class="item-total">

            <span>
              상품 금액
            </span>

            <strong>
              {{ formatPrice(getItemTotal(product)) }} 원
            </strong>

          </div>


          <!-- 장바구니 버튼:点击并入购物车后,
              卡片数量清零、按钮变灰,
              商品只能在右侧购物车里查看/调整 -->
          <button
            class="cart-btn"
            @click="addToCart(product)"
            :disabled="getQuantity(product.id) === 0"
          >
            🛒 장바구니
          </button>


          <!-- 成功 -->
          <p
            v-if="successId === product.id"
            class="success"
          >
            장바구니에 추가되었습니다.
          </p>


          <!-- 错误 -->
          <p
            v-if="errorId === product.id"
            class="error"
          >
            {{ errorMessage }}
          </p>

        </div>

      </div>

        </div>

      </section>

    </main>

    </template>


    <!-- 购买记录 -->
    <section class="history-section">

      <div class="history-header">

        <div>
          <p class="history-small">
            Purchase History
          </p>

          <h2>
            구매 기록
          </h2>
        </div>

        <button
          class="history-refresh-btn"
          @click="loadPurchaseHistory"
        >
          ↻ 새로고침
        </button>

      </div>


      <!-- 没有购买记录 -->
      <div
        v-if="purchaseHistory.length === 0"
        class="empty-history"
      >
        아직 구매 기록이 없습니다.
      </div>


      <!-- 购买记录 -->
      <div
        v-else
        class="history-list"
      >

        <div
          v-for="record in visibleHistory"
          :key="record.id"
          class="history-card"
        >

          <div class="history-product">

            <div class="history-image">

              <img
                :src="`/images/${record.product}.png`"
                :alt="getProductName(record.product)"
              />

            </div>

            <div>

              <h3>
                {{ getProductName(record.product) }}
              </h3>

              <p>
                {{ formatDate(record.purchased_at) }}
              </p>

            </div>

          </div>


          <div class="history-detail">

            <span>
              수량 × {{ record.quantity }}
            </span>

            <strong>
              {{ formatPrice(record.total_price) }} 원
            </strong>

            <button
              class="delete-history-btn"
              @click="deletePurchaseHistory(record)"
            >
              삭제
            </button>

          </div>

        </div>

      </div>

      <!-- 展开/收起全部记录 -->
      <button
        v-if="purchaseHistory.length > 5"
        class="history-toggle-btn"
        @click="historyExpanded = !historyExpanded"
      >
        {{ historyExpanded ? "접기" : `전체 보기 (${purchaseHistory.length}개)` }}
      </button>

        </section>

    <!-- 右侧:查看购物车 + 一键结算(两个独立按钮) -->
    <div class="side-cart">

      <!-- 查看购物车清单 -->
      <button
        class="cart-view-btn"
        @click="cartOpen = !cartOpen"
      >
        <span class="cart-view-icon">
          🛒
        </span>

        <span>
          장바구니
        </span>

        <span
          v-if="selectedCount > 0"
          class="cart-view-badge"
        >
          {{ selectedCount }}
        </span>

      </button>


      <!-- 一键全部购买(只有确认过的商品才计入) -->
      <button
        class="buy-all-btn"
        :disabled="bulkBuying || selectedCount === 0"
        @click="buyAll"
      >
        <span class="buy-all-icon">
          💳
        </span>

        <span>
          {{ bulkBuying ? "구매 중..." : "모두 구매" }}
        </span>

        <span class="buy-all-price">
          {{ formatPrice(totalPrice) }} 원
        </span>

      </button>

    </div>


    <!-- 购物车清单面板(可调整数量) -->
    <div
      v-if="cartOpen"
      class="cart-panel"
    >

      <div class="cart-panel-title">

        <span>
          장바구니
        </span>

        <span
          v-if="selectedCount > 0"
          class="cart-panel-sub"
        >
          {{ selectedCount }}종 / {{ totalQuantity }}개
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
          {{ formatPrice(totalPrice) }} 원
        </strong>

      </div>

    </div>


    <!-- 一键回到顶部 -->
    <button
      class="top-btn"
      @click="goTop"
    >
      ↑ TOP
    </button>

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
  success: toastSuccess,
  error: toastError
} = useToast()


// 商品
const products = ref([])


// 推荐信息
const recommendations = ref([])
const productReasons = ref({})

// 每个商品的累计购买次数（当前用户）
const productPurchaseCounts = ref({})

// 每个商品卡片的临时选择数量
// (点"장바구니"并入购物车后清零)
const quantities = ref({})


// 购买记录
const purchaseHistory = ref([])


// 状态
const successId = ref(null)

const errorId = ref(null)

const errorMessage = ref("")

// 一键购买中
const bulkBuying = ref(false)


// 当前用户名(header 问候)
const userName = ref("")


// 初始加载 / 服务器连接失败状态
const initialLoading = ref(true)

const loadError = ref(false)


// TOP 5 推荐标记
const productIsTop5 = ref({})


// 购物车内数量(id -> 数量,持久化,
// 只能通过右侧购物车面板查看/调整)
const cartQuantities = ref({})


// 购物车清单面板开关
const cartOpen = ref(false)


// 购买记录展开状态(默认只显示最近 5 条)
const historyExpanded = ref(false)


// 搜索 & 分类筛选
const searchText = ref("")

const selectedCategory = ref("all")


// 分类标签（和数据库 category 一致）
const categoryTabs = [
  { key: "all", label: "전체" },
  { key: "drink", label: "음료" },
  { key: "snack", label: "간식" },
  { key: "instant", label: "즉석식품" },
  { key: "fruit", label: "과일" },
  { key: "daily", label: "생활용품" },
  { key: "other", label: "기타" }
]


// 搜索 + 分类过滤后的商品
const filteredProducts = computed(() => {

  const keyword = searchText.value.trim()

  return products.value.filter(product => {

    const matchCategory =
      selectedCategory.value === "all" ||
      product.category === selectedCategory.value

    const matchKeyword =
      !keyword ||
      product.name.includes(keyword) ||
      product.brand.includes(keyword)

    return matchCategory && matchKeyword

  })

})


// 按类别分组（同类商品放在一起展示）
const groupedProducts = computed(() => {

  const groups = []

  categoryTabs.forEach(category => {

    if (category.key === "all") {
      return
    }

    const items = filteredProducts.value.filter(
      product => product.category === category.key
    )

    if (items.length > 0) {

      groups.push({
        key: category.key,
        label: category.label,
        products: items
      })

    }

  })

  return groups

})


// 获取当前用户
const getCurrentUser = () => {

  const userData =
    localStorage.getItem("user")

  if (!userData) {

    router.push("/login")

    return null

  }

  return JSON.parse(userData)

}


// 购物车持久化:按用户存 localStorage,
// 刷新/切页回来数量不丢
const getCartKey = () => {

  const user = getCurrentUser()

  return user ? `cart_${user.id}` : "cart_guest"

}


const readCart = () => {

  try {

    return JSON.parse(
      localStorage.getItem(getCartKey()) || "{}"
    )

  } catch (error) {

    return {}

  }

}


// 保存购物车内容(cartQuantities 即购物车本体)
const saveCart = () => {

  localStorage.setItem(
    getCartKey(),
    JSON.stringify(cartQuantities.value)
  )

}


// 默认只显示最近 5 条购买记录,可展开全部
const visibleHistory = computed(() => {

  return historyExpanded.value
    ? purchaseHistory.value
    : purchaseHistory.value.slice(0, 5)

})


// 获取商品
const loadProducts = async () => {

  try {

    const response = await axios.get(
      "http://127.0.0.1:8000/api/products/"
    )

    products.value = response.data

    // 恢复购物车内容
    // (卡片选择数量一律从 0 开始)
    const savedCart = readCart()

    products.value.forEach(product => {

      quantities.value[product.id] = 0

      cartQuantities.value[product.id] =
        savedCart[product.id] || 0

    })

    loadError.value = false

  } catch (error) {

    console.log(error)

    loadError.value = true

  }

}


// 获取推荐理由
const loadRecommendations = async () => {

  const user = getCurrentUser()

  if (!user) {
    return
  }

  try {

    const response = await axios.get(
      `http://127.0.0.1:8000/api/recommend/all/${user.id}/`
    )

    const allRecommendations = response.data

    // TOP 5 추천
    recommendations.value =
      allRecommendations
        .filter(item => item.is_top5)
        .sort((a, b) => b.score - a.score)
        .slice(0, 5)

    // 모든 상품의 추천 이유
    productReasons.value = {}

    productPurchaseCounts.value = {}

    allRecommendations.forEach(item => {

      productReasons.value[item.id] =
        item.reason

      productPurchaseCounts.value[item.id] =
        item.purchase_count || 0

      productIsTop5.value[item.id] =
        item.is_top5 || false

    })

  } catch (error) {

    console.error(
      "추천 상품을 불러오지 못했습니다.",
      error
    )

    toastError("추천 정보를 불러오지 못했습니다.")

  }
}

// 获取购买记录
const loadPurchaseHistory = async () => {

  const user = getCurrentUser()

  if (!user) {
    return
  }

  try {

    const response = await axios.get(
      "http://127.0.0.1:8000/api/orders/"
    )

    const records =
      Array.isArray(response.data)
        ? response.data
        : []

    purchaseHistory.value =
      records
        .filter(record => {

          return Number(record.user) ===
            Number(user.id)

        })
        .sort((a, b) => {

          return new Date(b.purchased_at) -
            new Date(a.purchased_at)

        })

  } catch (error) {

    console.log(error)

    toastError("구매 기록을 불러오지 못했습니다.")

  }

}


// 删除购买记录
const deletePurchaseHistory = async (record) => {

  const user = getCurrentUser()

  if (!user) {
    return
  }

  try {

    await axios.delete(
      `http://127.0.0.1:8000/api/orders/${record.id}/`,
      {
        params: {
          user_id: user.id
        }
      }
    )

    toastSuccess("구매 기록이 삭제되었습니다.")

    // 구매 기록 다시 불러오기
    await loadPurchaseHistory()

    // 추천 상품 다시 계산
    await loadRecommendations()

  } catch (error) {

    console.error(
      "구매 기록 삭제 실패:",
      error
    )

    toastError("구매 기록 삭제에 실패했습니다.")

  }

}


// 获取数量
const getQuantity = (productId) => {

  return quantities.value[productId] || 0

}


// 增加卡片选择数量
// (只是临时选择,不影响右侧购物车)
const increaseQuantity = (product) => {

  successId.value = null

  errorId.value = null

  const current =
    quantities.value[product.id] || 0

  quantities.value[product.id] =
    current + 1

}


// 减少卡片选择数量
const decreaseQuantity = (product) => {

  successId.value = null

  errorId.value = null

  const current =
    quantities.value[product.id] || 0

  if (current > 0) {

    quantities.value[product.id] =
      current - 1

  }

}


// 购物车内数量
const getCartQuantity = (productId) => {

  return cartQuantities.value[productId] || 0

}


// 当前商品小计
const getItemTotal = (product) => {

  const quantity =
    getQuantity(product.id)

  return Number(product.price) *
    quantity

}


// 购物车内的商品(购物车数量 > 0 的)
const selectedProducts = computed(() => {

  return products.value.filter(
    product =>
      (cartQuantities.value[product.id] || 0) > 0
  )

})


// 购物车内商品种类数
const selectedCount = computed(() => {
  return selectedProducts.value.length
})


// 购物车内商品总件数
const totalQuantity = computed(() => {

  return selectedProducts.value.reduce(
    (total, product) =>
      total + getCartQuantity(product.id),
    0
  )

})


// 购物车清单(面板显示用)
const cartItems = computed(() => {

  return selectedProducts.value.map(product => ({

    id: product.id,
    name: product.name,
    price: product.price,
    quantity: getCartQuantity(product.id)

  }))

})


// 面板里直接加减购物车数量(减到 0 移出购物车)
const changeCartQuantity = (productId, change) => {

  const next =
    (cartQuantities.value[productId] || 0) + change

  if (next <= 0) {

    delete cartQuantities.value[productId]

  } else {

    cartQuantities.value[productId] = next

  }

  saveCart()

}


// 购物车总价
const totalPrice = computed(() => {

  return selectedProducts.value.reduce(
    (total, product) => {

      return total +
        Number(product.price) *
        getCartQuantity(product.id)

    },
    0
  )

})


// 一键购买全部已选商品
const buyAll = async () => {

  const user = getCurrentUser()

  if (!user) {
    return
  }


  const items = selectedProducts.value

  if (items.length === 0) {

    toastError("구매할 상품의 수량을 선택해주세요.")

    return
  }


  bulkBuying.value = true

  try {

    // 逐个提交购买记录
    for (const product of items) {

      const quantity = getCartQuantity(product.id)

      const total =
        Number(product.price) * quantity

      await axios.post(
        "http://127.0.0.1:8000/api/orders/",
        {
          user: user.id,
          product: product.id,
          quantity: quantity,
          total_price: total.toFixed(2)
        }
      )

    }


    // 清空购物车
    items.forEach(product => {

      cartQuantities.value[product.id] = 0

    })

    saveCart()


    toastSuccess(
      `상품 ${items.length}종의 구매가 완료되었습니다.`
    )


    await loadPurchaseHistory()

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


// 格式化价格
const formatPrice = (price) => {

  return Number(price).toLocaleString("ko-KR")

}


// 推荐理由
const splitReasons = (reason) => {

  if (!reason) {
    return []
  }

  return reason.split(" / ")

}


// 商品名称
const getProductName = (productId) => {

  const product =
    products.value.find(
      item =>
        Number(item.id) === Number(productId)
    )

  return product
    ? product.name
    : "상품"

}


// 时间
const formatDate = (date) => {

  if (!date) {
    return ""
  }

  return new Date(date).toLocaleString(
    "ko-KR",
    {
      year: "numeric",
      month: "2-digit",
      day: "2-digit",
      hour: "2-digit",
      minute: "2-digit"
    }
  )

}


// 장바구니:把卡片选的数量并入购物车
// (点击后卡片数量清零、按钮变灰;
//   商品只能在右侧购物车里查看/调整)
const addToCart = (product) => {

  successId.value = null

  errorId.value = null

  errorMessage.value = ""


  const quantity =
    getQuantity(product.id)


  if (quantity <= 0) {

    errorId.value =
      product.id

    errorMessage.value =
      "구매 수량을 선택해주세요."

    return

  }


  // 并入购物车(已有数量会累加)
  cartQuantities.value[product.id] =
    getCartQuantity(product.id) + quantity

  saveCart()


  // 卡片选择清零,按钮回到禁用状态
  quantities.value[product.id] = 0

  successId.value =
    product.id

}


// 推荐页面
const goRecommendation = () => {

  router.push("/recommend")

}

// 回到页面顶部
const goTop = () => {

  window.scrollTo({
    top: 0,
    behavior: "smooth"
  })

}


// 登出
const logout = () => {

  localStorage.removeItem("user")

  router.push("/login")

}


// 初始加载(页面挂载和重试按钮共用)
const initialLoad = async () => {

  initialLoading.value = true

  await loadProducts()

  // 商品都连不上时,后面的请求跳过,
  // 避免重复弹一串错误提示
  if (!loadError.value) {

    await loadRecommendations()

    await loadPurchaseHistory()

  }

  initialLoading.value = false

}


// 页面加载
onMounted(async () => {

  const user =
    getCurrentUser()

  if (!user) {
    return
  }

  userName.value =
    user.name || ""

  await initialLoad()

})

</script>


<style scoped>

* {
  box-sizing: border-box;
}


/* 页面 */

.page {
  min-height: 100vh;
  background: #f6f7fb;
  padding: 40px 20px 70px;
}


/* 顶部 */

.header {
  max-width: 1000px;
  margin: 0 auto 35px;
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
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


/* 用户问候 */

.user-greeting {
  margin-top: 10px;
  font-size: 14px;
  font-weight: 600;
  color: #555;
}


/* 顶部按钮 */

.header-buttons {
  display: flex;
  gap: 10px;
}


.recommend-btn,
.logout-btn {
  border: none;
  padding: 11px 18px;
  border-radius: 10px;
  cursor: pointer;
  font-size: 14px;
}


.recommend-btn {
  background: #222;
  color: white;
}


.recommend-btn:hover {
  opacity: 0.85;
}


.logout-btn {
  background: #eee;
  color: #333;
}


.logout-btn:hover {
  background: #ddd;
}


/* 搜索 + 分类工具栏 */

.toolbar {
  max-width: 1000px;
  margin: 0 auto 35px;
  display: flex;
  flex-direction: column;
  gap: 14px;
}


.search-box {
  display: flex;
  align-items: center;
  gap: 10px;
  background: white;
  border: 1px solid #e8e8e8;
  border-radius: 12px;
  padding: 0 16px;
  box-shadow:
    0 4px 15px
    rgba(0, 0, 0, 0.04);
}


.search-icon {
  font-size: 15px;
}


.search-box input {
  flex: 1;
  height: 50px;
  border: none;
  outline: none;
  font-size: 15px;
  background: transparent;
}


.search-box input::placeholder {
  color: #aaa;
}


.search-clear-btn {
  border: none;
  background: #eee;
  color: #555;
  width: 26px;
  height: 26px;
  border-radius: 50%;
  cursor: pointer;
  font-size: 12px;
}


.search-clear-btn:hover {
  background: #ddd;
}


.category-tabs {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}


.category-tab {
  border: 1px solid #e0e0e0;
  background: white;
  color: #555;
  padding: 9px 16px;
  border-radius: 20px;
  font-size: 14px;
  cursor: pointer;
  transition:
    background 0.15s,
    color 0.15s,
    border-color 0.15s;
}


.category-tab:hover {
  border-color: #bbb;
}


.category-tab.active {
  background: #222;
  border-color: #222;
  color: white;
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


/* 没有搜索结果 */

.empty-products {
  max-width: 1000px;
  margin: 0 auto;
  padding: 60px 20px;
  background: white;
  border-radius: 16px;
  border: 1px solid #e8e8e8;
  text-align: center;
  color: #888;
  font-size: 15px;
}


/* 分类区块 */

.category-section {
  max-width: 1000px;
  margin: 0 auto 35px;
}


.category-title {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 16px;
}


.category-title h2 {
  margin: 0;
  font-size: 22px;
}


.category-count {
  color: #777;
  font-size: 13px;
  background: #f0f0f0;
  padding: 4px 10px;
  border-radius: 10px;
}


/* 商品列表 */

.product-list {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
}


/* 商品卡片 */

.product-card {
  position: relative;
  background: white;
  border-radius: 16px;
  padding: 24px;
  border: 1px solid #e8e8e8;
  box-shadow:
    0 4px 15px
    rgba(0, 0, 0, 0.04);
  transition:
    transform 0.2s,
    box-shadow 0.2s;
}


/* TOP 5 推荐徽章 */

.top5-badge {
  position: absolute;
  top: 14px;
  right: 14px;
  padding: 5px 10px;
  border-radius: 8px;
  background: #fff4cc;
  color: #8a6800;
  font-size: 12px;
  font-weight: 700;
  z-index: 1;
}


.product-card:hover {
  transform: translateY(-3px);
  box-shadow:
    0 8px 25px
    rgba(0, 0, 0, 0.08);
}


/* 商品图片 */

.product-image {
  width: 100%;
  height: 180px;
  display: flex;
  justify-content: center;
  align-items: center;
  margin-bottom: 18px;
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


/* 商品信息 */

.product-info h2 {
  margin: 0;
  font-size: 22px;
}


.brand {
  margin: 7px 0 0;
  color: #888;
  font-size: 14px;
}


/* 购买次数（和首页一致） */

.purchase-count {

  margin: 4px 0 0;

  color: #aaa;

  font-size: 12px;

}


.price {
  margin-top: 18px;
  font-size: 22px;
  font-weight: 700;
}


/* 推荐理由 */

.reason-box {
  margin-top: 18px;
  padding: 14px;
  background: #f7f7f7;
  border-radius: 10px;
}


.reason-title {
  margin-bottom: 10px;
  font-size: 14px;
  font-weight: 700;
}


.reason-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 7px;
}


.reason-tag {
  display: inline-block;
  padding: 6px 9px;
  border-radius: 7px;
  background: white;
  border: 1px solid #e5e5e5;
  color: #555;
  font-size: 12px;
}


/* 数量 */

.quantity-section {
  margin-top: 20px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}


.quantity-label {
  font-size: 14px;
  font-weight: 600;
}


.quantity-control {
  display: flex;
  align-items: center;
  gap: 15px;
}


.quantity-control button {
  width: 34px;
  height: 34px;
  border: 1px solid #ddd;
  border-radius: 8px;
  background: white;
  font-size: 20px;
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
  min-width: 25px;
  text-align: center;
  font-size: 15px;
  font-weight: 600;
}


/* 商品小计 */

.item-total {
  margin-top: 14px;
  padding-top: 14px;
  border-top: 1px solid #eee;
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 14px;
  color: #777;
}


.item-total strong {
  color: #222;
  font-size: 16px;
}


/* 장바구니 버튼 */

.cart-btn {
  width: 100%;
  height: 48px;
  margin-top: 18px;
  border: none;
  border-radius: 10px;
  background: #222;
  color: white;
  font-size: 15px;
  cursor: pointer;
}


.cart-btn:hover {
  opacity: 0.85;
}


.cart-btn:disabled {
  opacity: 0.45;
  cursor: not-allowed;
}


/* 成功 */

.success {
  margin-top: 12px;
  color: #2e7d32;
  font-size: 14px;
  text-align: center;
}


/* 错误 */

.error {
  margin-top: 12px;
  color: #e53935;
  font-size: 14px;
  text-align: center;
}


/* 购买记录 */

.history-section {
  max-width: 1000px;
  margin: 35px auto 0;
}


.history-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  margin-bottom: 18px;
}


.history-small {
  margin: 0 0 5px;
  color: #888;
  font-size: 13px;
  letter-spacing: 0.5px;
}


.history-header h2 {
  margin: 0;
  font-size: 25px;
}


.history-refresh-btn {
  border: none;
  padding: 9px 14px;
  border-radius: 9px;
  background: #eee;
  color: #333;
  cursor: pointer;
}


.history-refresh-btn:hover {
  background: #ddd;
}


/* 没有购买记录 */

.empty-history {
  padding: 35px;
  background: white;
  border-radius: 14px;
  border: 1px solid #e8e8e8;
  text-align: center;
  color: #888;
}


/* 购买记录 */

.history-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}


.history-card {
  background: white;
  padding: 16px 20px;
  border-radius: 14px;
  border: 1px solid #e8e8e8;
  display: flex;
  justify-content: space-between;
  align-items: center;
}


.history-product {
  display: flex;
  align-items: center;
  gap: 14px;
}


.history-image {
  width: 65px;
  height: 65px;
  border-radius: 10px;
  background: #f7f7f7;
  overflow: hidden;
  display: flex;
  align-items: center;
  justify-content: center;
}


.history-image img {
  width: 100%;
  height: 100%;
  object-fit: contain;
}


.history-product h3 {
  margin: 0;
  font-size: 16px;
}


.history-product p {
  margin: 6px 0 0;
  color: #999;
  font-size: 12px;
}


.history-detail {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 6px;
}


.history-detail span {
  color: #777;
  font-size: 13px;
}


.history-detail strong {
  font-size: 16px;
}

/* 구매 기록 삭제 버튼 */

.delete-history-btn {
  margin-top: 4px;
  padding: 6px 12px;
  border: none;
  border-radius: 7px;
  background: #eee;
  color: #555;
  font-size: 12px;
  cursor: pointer;
}


.delete-history-btn:hover {
  background: #ddd;
  color: #222;
}


/* 展开/收起全部购买记录 */

.history-toggle-btn {
  display: block;
  margin: 14px auto 0;
  border: none;
  padding: 10px 18px;
  border-radius: 9px;
  background: #eee;
  color: #333;
  font-size: 13px;
  cursor: pointer;
}


.history-toggle-btn:hover {
  background: #ddd;
}
/* 右侧侧边:查看购物车 + 一键结算 */

.side-cart {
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

.cart-view-btn {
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
  box-shadow:
    0 4px 15px
    rgba(0, 0, 0, 0.2);
  transition: opacity 0.2s;
}


.cart-view-btn:hover {
  opacity: 0.85;
}


.cart-view-icon {
  font-size: 20px;
  line-height: 1;
}


.cart-view-badge {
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


/* 一键全部购买按钮 */

.buy-all-btn {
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
  box-shadow:
    0 4px 15px
    rgba(0, 0, 0, 0.2);
  transition: opacity 0.2s;
}


.buy-all-btn:hover {
  opacity: 0.85;
}


.buy-all-btn:disabled {
  opacity: 0.45;
  cursor: not-allowed;
}


.buy-all-icon {
  font-size: 20px;
  line-height: 1;
}


/* 购物车里的总价 */

.buy-all-price {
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
  box-shadow:
    0 8px 30px
    rgba(0, 0, 0, 0.15);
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


/* 一键回到顶部 */

.top-btn {
  position: fixed;
  right: 25px;
  bottom: 25px;
  width: 52px;
  height: 52px;
  border: none;
  border-radius: 50%;
  background: #222;
  color: white;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  box-shadow:
    0 4px 15px
    rgba(0, 0, 0, 0.15);
  z-index: 1000;
}

.top-btn:hover {
  opacity: 0.85;
}

/* 手机端 */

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

  .product-info h2 {
    font-size: 19px;
  }

  .history-card {
    align-items: flex-start;
    gap: 15px;
  }

  .history-detail {
    min-width: 90px;
  }

  .side-cart {
    right: 12px;
  }

  .cart-view-btn,
  .buy-all-btn {
    min-width: 72px;
    padding: 12px 8px;
    font-size: 12px;
  }

  .cart-view-icon,
  .buy-all-icon {
    font-size: 17px;
  }

  .buy-all-price {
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
