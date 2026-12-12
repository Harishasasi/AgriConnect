package com.agriconnect.data.remote

import com.agriconnect.data.remote.dto.*
import okhttp3.MultipartBody
import okhttp3.RequestBody
import retrofit2.Response
import retrofit2.http.*

/**
 * AgriConnect Retrofit API interface.
 * All endpoints match the FastAPI backend at /api/v1/
 */
interface ApiService {

    // ─── Authentication ──────────────────────────────────────────────────
    @POST("auth/register/farmer")
    suspend fun registerFarmer(@Body request: FarmerRegisterRequest): Response<RegisterResponse>

    @POST("auth/register/customer")
    suspend fun registerCustomer(@Body request: CustomerRegisterRequest): Response<RegisterResponse>

    @POST("auth/verify-otp")
    suspend fun verifyOtp(@Body request: OTPVerifyRequest): Response<TokenResponse>

    @POST("auth/login")
    suspend fun login(@Body request: LoginRequest): Response<TokenResponse>

    @POST("auth/forgot-password")
    suspend fun forgotPassword(@Body request: ForgotPasswordRequest): Response<MessageResponse>

    @POST("auth/reset-password")
    suspend fun resetPassword(@Body request: ResetPasswordRequest): Response<MessageResponse>

    @POST("auth/resend-otp")
    suspend fun resendOtp(@Body request: OTPVerifyRequest): Response<MessageResponse>

    @PUT("auth/fcm-token")
    suspend fun updateFcmToken(@Body request: FcmTokenRequest): Response<MessageResponse>

    // ─── Products (Public) ───────────────────────────────────────────────
    @GET("products")
    suspend fun getProducts(
        @Query("lat") lat: Double? = null,
        @Query("lng") lng: Double? = null,
        @Query("radius_km") radiusKm: Int? = null,
        @Query("category_id") categoryId: Int? = null,
        @Query("search") search: String? = null,
        @Query("min_price") minPrice: Float? = null,
        @Query("max_price") maxPrice: Float? = null,
        @Query("is_organic") isOrganic: Boolean? = null,
        @Query("sort_by") sortBy: String? = null,
        @Query("page") page: Int = 1,
        @Query("page_size") pageSize: Int = 20,
    ): Response<ProductListResponse>

    @GET("products/categories")
    suspend fun getCategories(): Response<List<CategoryDto>>

    @GET("products/recommendations")
    suspend fun getRecommendations(
        @Query("lat") lat: Double,
        @Query("lng") lng: Double,
        @Query("customer_id") customerId: String? = null,
    ): Response<List<ProductDto>>

    @GET("products/featured")
    suspend fun getFeaturedProducts(): Response<List<ProductDto>>

    @GET("products/autocomplete")
    suspend fun autocomplete(
        @Query("q") query: String,
        @Query("lat") lat: Double? = null,
        @Query("lng") lng: Double? = null,
    ): Response<List<String>>

    @GET("products/{id}")
    suspend fun getProduct(@Path("id") productId: String): Response<ProductDto>

    // ─── Farmer Products ─────────────────────────────────────────────────
    @Multipart
    @POST("farmers/products")
    suspend fun createProduct(
        @Part image: MultipartBody.Part?,
        @Part("name") name: RequestBody,
        @Part("category_id") categoryId: RequestBody,
        @Part("is_organic") isOrganic: RequestBody,
        @Part("quantity") quantity: RequestBody,
        @Part("unit") unit: RequestBody,
        @Part("price_per_unit") pricePerUnit: RequestBody,
        @Part("stock_available") stockAvailable: RequestBody,
        @Part("delivery_radius_km") deliveryRadiusKm: RequestBody,
        @Part("description") description: RequestBody? = null,
        @Part("harvest_date") harvestDate: RequestBody? = null,
        @Part("expiry_date") expiryDate: RequestBody? = null,
        @Part("latitude") latitude: RequestBody? = null,
        @Part("longitude") longitude: RequestBody? = null,
    ): Response<ProductDto>

    @GET("farmers/products")
    suspend fun getFarmerProducts(
        @Query("status") status: String = "all",
        @Query("page") page: Int = 1,
        @Query("page_size") pageSize: Int = 20
    ): Response<ProductListResponse>

    @Multipart
    @PUT("farmers/products/{id}")
    suspend fun updateProduct(
        @Path("id") productId: String,
        @Part image: MultipartBody.Part?,
        @Part("name") name: RequestBody? = null,
        @Part("price_per_unit") pricePerUnit: RequestBody? = null,
        @Part("stock_available") stockAvailable: RequestBody? = null,
        @Part("is_active") isActive: RequestBody? = null,
    ): Response<ProductDto>

    @DELETE("farmers/products/{id}")
    suspend fun deleteProduct(@Path("id") productId: String): Response<MessageResponse>

    @GET("farmers/profile")
    suspend fun getFarmerProfile(): Response<FarmerProfileDto>

    @PUT("farmers/profile")
    suspend fun updateFarmerProfile(@Body request: Map<String, String>): Response<FarmerProfileDto>

    @GET("customers/profile")
    suspend fun getCustomerProfile(): Response<CustomerProfileDto>

    @PUT("customers/profile")
    suspend fun updateCustomerProfile(@Body request: Map<String, String>): Response<CustomerProfileDto>

    @GET("farmers/dashboard")
    suspend fun getFarmerDashboard(): Response<DashboardStatsDto>

    @GET("farmers/orders")
    suspend fun getFarmerOrders(
        @Query("status") status: String = "all",
        @Query("page") page: Int = 1,
        @Query("page_size") pageSize: Int = 20
    ): Response<List<FarmerOrderDto>>

    @PUT("farmers/orders/{id}/status")
    suspend fun updateOrderStatus(
        @Path("id") orderItemId: String,
        @Body body: FarmerOrderUpdateStatusDto,
    ): Response<MessageResponse>

    @GET("farmers/earnings/daily")
    suspend fun getDailyEarnings(@Query("days") days: Int = 7): Response<EarningsDailyDto>

    @GET("farmers/earnings/monthly")
    suspend fun getMonthlyEarnings(@Query("months") months: Int = 12): Response<EarningsMonthlyDto>

    // ─── Cart ────────────────────────────────────────────────────────────
    @POST("orders/cart")
    suspend fun addToCart(@Body request: CartAddRequest): Response<MessageResponse>

    @GET("orders/cart")
    suspend fun getCart(): Response<CartResponseDto>

    @PUT("orders/cart/{id}")
    suspend fun updateCartItem(@Path("id") itemId: String, @Body request: CartUpdateRequest): Response<CartItemDto>

    @DELETE("orders/cart/{id}")
    suspend fun removeCartItem(@Path("id") itemId: String): Response<MessageResponse>

    @DELETE("orders/cart")
    suspend fun clearCart(): Response<MessageResponse>

    @PUT("orders/cart/{id}/save-later")
    suspend fun saveForLater(@Path("id") itemId: String): Response<MessageResponse>

    // ─── Customer Endpoints ──────────────────────────────────────────────
    @POST("customers/pre-orders")
    suspend fun createPreOrder(@Body request: PreOrderCreateRequest): Response<PreOrderResponseDto>

    @GET("customers/pre-orders")
    suspend fun getPreOrders(): Response<List<PreOrderResponseDto>>

    // ─── Orders ──────────────────────────────────────────────────────────
    @POST("orders")
    suspend fun placeOrder(@Body request: OrderCreateRequest): Response<RazorpayOrderDto>

    @GET("orders/customer/history")
    suspend fun getOrderHistory(): Response<List<OrderDto>>

    @GET("orders/{order_id}")
    suspend fun getOrder(@Path("order_id") orderId: String): Response<OrderDto>

    @PUT("orders/{order_id}/cancel")
    suspend fun cancelOrder(@Path("order_id") orderId: String): Response<Void>

    @GET("delivery/track/{order_id}")
    suspend fun trackOrder(@Path("order_id") orderId: String): Response<OrderDto>

    // ─── Payments ────────────────────────────────────────────────────────
    @POST("payments/verify")
    suspend fun verifyPayment(@Body request: PaymentVerifyRequest): Response<PaymentVerifyResponse>

    // ─── Delivery ────────────────────────────────────────────────────────

    // ─── Notifications ───────────────────────────────────────────────────
    @GET("notifications")
    suspend fun getNotifications(): Response<List<Map<String, Any>>>

    @PUT("notifications/{id}/read")
    suspend fun markNotificationRead(@Path("id") id: String): Response<MessageResponse>

    @PUT("notifications/read-all")
    suspend fun markAllRead(): Response<MessageResponse>

    @GET("notifications/unread-count")
    suspend fun getUnreadCount(): Response<Map<String, Int>>

    // ─── Reviews ─────────────────────────────────────────────────────────
    @GET("notifications/reviews/product/{id}")
    suspend fun getProductReviews(@Path("id") productId: String): Response<RatingSummaryDto>

    // ─── Reports ─────────────────────────────────────────────────────────
    @GET("reports/farmer/summary")
    suspend fun getFarmerReports(
        @Query("start_date") startDate: String? = null,
        @Query("end_date") endDate: String? = null,
    ): Response<Map<String, Any>>
}
