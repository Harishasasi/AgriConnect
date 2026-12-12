package com.agriconnect.presentation.navigation

import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Scaffold
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Modifier
import androidx.navigation.NavHostController
import androidx.navigation.NavType
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.currentBackStackEntryAsState
import androidx.navigation.compose.rememberNavController
import androidx.navigation.navArgument
import com.agriconnect.presentation.auth.CustomerRegisterScreen
import com.agriconnect.presentation.auth.FarmerRegisterScreen
import com.agriconnect.presentation.auth.LandingScreen
import com.agriconnect.presentation.auth.LoginScreen
import com.agriconnect.presentation.auth.OTPVerificationScreen
import com.agriconnect.presentation.common.AgriBottomNavBar
import com.agriconnect.presentation.common.CustomerNavItems
import com.agriconnect.presentation.common.FarmerNavItems
import com.agriconnect.presentation.customer.cart.CartScreen
import com.agriconnect.presentation.customer.cart.CheckoutScreen
import com.agriconnect.presentation.customer.home.CustomerHomeScreen
import com.agriconnect.presentation.customer.order.OrderConfirmationScreen
import com.agriconnect.presentation.customer.order.OrderHistoryScreen
import com.agriconnect.presentation.customer.order.OrderTrackingScreen
import com.agriconnect.presentation.customer.preorder.PreOrderScreen
import com.agriconnect.presentation.customer.product.ProductDetailScreen
import com.agriconnect.presentation.customer.search.SearchScreen
import com.agriconnect.presentation.farmer.dashboard.FarmerDashboardScreen
import com.agriconnect.presentation.farmer.orders.FarmerOrdersScreen
import com.agriconnect.presentation.farmer.products.AddProductScreen
import com.agriconnect.presentation.farmer.products.EditProductScreen
import com.agriconnect.presentation.farmer.products.FarmerProductsScreen
import com.agriconnect.presentation.farmer.reports.FarmerReportsScreen
import com.agriconnect.presentation.notification.NotificationScreen
import com.agriconnect.presentation.review.ReviewScreen
import com.agriconnect.presentation.splash.SplashScreen

/**
 * ─── Navigation Routes ─────────────────────────────────────────────────────
 */
sealed class Screen(val route: String) {
    object Splash     : Screen("splash")
    object Landing    : Screen("landing")
    object Login      : Screen("login")
    object FarmerRegister   : Screen("register/farmer")
    object CustomerRegister : Screen("register/customer")
    object OTPVerify  : Screen("otp/{userId}/{userType}") {
        fun createRoute(userId: String, userType: String) = "otp/$userId/$userType"
    }
    object ForgotPassword : Screen("forgot-password")
    object ResetPassword  : Screen("reset-password/{mobile}/{role}") {
        fun createRoute(mobile: String, role: String) = "reset-password/$mobile/$role"
    }

    // ─── Farmer Shell (has bottom nav) ──────────────────────────────────────
    object FarmerShell    : Screen("farmer_shell")
    object FarmerHome     : Screen("farmer/home")
    object FarmerProducts : Screen("farmer/products")
    object FarmerAddProduct: Screen("farmer/products/add")
    object FarmerEditProduct: Screen("farmer/products/edit/{productId}") {
        fun createRoute(productId: String) = "farmer/products/edit/$productId"
    }
    object FarmerOrders   : Screen("farmer/orders")
    object FarmerEarnings : Screen("farmer/earnings")
    object FarmerProfile  : Screen("farmer/profile")
    object FarmerReports  : Screen("farmer/reports")

    // ─── Customer Shell (has bottom nav) ────────────────────────────────────
    object CustomerShell    : Screen("customer_shell")
    object CustomerHome     : Screen("customer/home")
    object CustomerSearch   : Screen("customer/search")
    object ProductDetail    : Screen("customer/product/{productId}") {
        fun createRoute(productId: String) = "customer/product/$productId"
    }
    object Cart             : Screen("customer/cart")
    object Checkout         : Screen("customer/checkout")
    object Payment          : Screen("customer/payment/{orderId}") {
        fun createRoute(orderId: String) = "customer/payment/$orderId"
    }
    object OrderConfirmation: Screen("customer/order-confirmed/{orderId}") {
        fun createRoute(orderId: String) = "customer/order-confirmed/$orderId"
    }
    object OrderTracking    : Screen("customer/track/{orderId}") {
        fun createRoute(orderId: String) = "customer/track/$orderId"
    }
    object OrderHistory     : Screen("customer/orders")
    object PreOrders        : Screen("customer/pre-orders")
    object CustomerProfile  : Screen("customer/profile")
    object Notifications    : Screen("notifications")
    object ReviewScreen     : Screen("review/{productId}/{orderId}") {
        fun createRoute(productId: String, orderId: String) = "review/$productId/$orderId"
    }
}

// ─── Bottom nav routes that should SHOW the bottom bar ───────────────────────
private val farmerBottomNavRoutes = setOf(
    Screen.FarmerHome.route,
    Screen.FarmerProducts.route,
    Screen.FarmerOrders.route,
    Screen.FarmerProfile.route,
)
private val customerBottomNavRoutes = setOf(
    Screen.CustomerHome.route,
    Screen.CustomerSearch.route,
    Screen.Cart.route,
    Screen.CustomerProfile.route,
    Screen.OrderHistory.route,
)

/**
 * ─── Farmer Shell: Scaffold with bottom nav bar ────────────────────────────
 */
@Composable
fun FarmerShell(rootNavController: NavHostController) {
    val farmerNavController = rememberNavController()
    val navBackStackEntry by farmerNavController.currentBackStackEntryAsState()
    val currentRoute = navBackStackEntry?.destination?.route

    Scaffold(
        bottomBar = {
            if (currentRoute in farmerBottomNavRoutes) {
                AgriBottomNavBar(
                    navController = farmerNavController,
                    items = FarmerNavItems,
                )
            }
        }
    ) { innerPadding ->
        NavHost(
            navController = farmerNavController,
            startDestination = Screen.FarmerHome.route,
            modifier = Modifier.padding(innerPadding)
        ) {
            composable(Screen.FarmerHome.route) {
                FarmerDashboardScreen(navController = farmerNavController)
            }
            composable(Screen.FarmerProducts.route) {
                FarmerProductsScreen(navController = farmerNavController)
            }
            composable(Screen.FarmerAddProduct.route) {
                AddProductScreen(navController = farmerNavController)
            }
            composable(
                route = Screen.FarmerEditProduct.route,
                arguments = listOf(navArgument("productId") { type = NavType.StringType }),
            ) { backStackEntry ->
                val productId = backStackEntry.arguments?.getString("productId") ?: ""
                EditProductScreen(productId = productId, navController = farmerNavController)
            }
            composable(Screen.FarmerOrders.route) {
                FarmerOrdersScreen(navController = farmerNavController)
            }
            composable(Screen.FarmerEarnings.route) {
                FarmerReportsScreen(navController = farmerNavController)
            }
            composable(Screen.FarmerProfile.route) {
                FarmerProfilePlaceholder(navController = farmerNavController)
            }
        }
    }
}

/**
 * ─── Customer Shell: Scaffold with bottom nav bar ──────────────────────────
 */
@Composable
fun CustomerShell(rootNavController: NavHostController) {
    val customerNavController = rememberNavController()
    val navBackStackEntry by customerNavController.currentBackStackEntryAsState()
    val currentRoute = navBackStackEntry?.destination?.route

    Scaffold(
        bottomBar = {
            if (currentRoute in customerBottomNavRoutes) {
                AgriBottomNavBar(
                    navController = customerNavController,
                    items = CustomerNavItems,
                )
            }
        }
    ) { innerPadding ->
        NavHost(
            navController = customerNavController,
            startDestination = Screen.CustomerHome.route,
            modifier = Modifier.padding(innerPadding)
        ) {
            composable(Screen.CustomerHome.route) {
                CustomerHomeScreen(navController = customerNavController)
            }
            composable(Screen.CustomerSearch.route) {
                SearchScreen(navController = customerNavController)
            }
            composable(
                route = Screen.ProductDetail.route,
                arguments = listOf(navArgument("productId") { type = NavType.StringType }),
            ) { backStackEntry ->
                val productId = backStackEntry.arguments?.getString("productId") ?: ""
                ProductDetailScreen(productId = productId, navController = customerNavController)
            }
            composable(Screen.Cart.route) {
                CartScreen(navController = customerNavController)
            }
            composable(Screen.Checkout.route) {
                CheckoutScreen(navController = customerNavController)
            }
            composable(Screen.OrderHistory.route) {
                OrderHistoryScreen(navController = customerNavController)
            }
            composable(
                route = Screen.OrderTracking.route,
                arguments = listOf(navArgument("orderId") { type = NavType.StringType }),
            ) { backStackEntry ->
                val orderId = backStackEntry.arguments?.getString("orderId") ?: ""
                OrderTrackingScreen(orderId = orderId, navController = customerNavController)
            }
            composable(
                route = Screen.OrderConfirmation.route,
                arguments = listOf(navArgument("orderId") { type = NavType.StringType }),
            ) { backStackEntry ->
                val orderId = backStackEntry.arguments?.getString("orderId") ?: ""
                OrderConfirmationScreen(orderId = orderId, navController = customerNavController)
            }
            composable(Screen.PreOrders.route) {
                PreOrderScreen(navController = customerNavController)
            }
            composable(Screen.Notifications.route) {
                NotificationScreen(emptyList(), {}, { _, _ -> })
            }
            composable(
                route = Screen.ReviewScreen.route,
                arguments = listOf(
                    navArgument("productId") { type = NavType.StringType },
                    navArgument("orderId") { type = NavType.StringType }
                )
            ) { backStackEntry ->
                val productId = backStackEntry.arguments?.getString("productId") ?: ""
                val orderId = backStackEntry.arguments?.getString("orderId") ?: ""
                ReviewScreen(
                    productId = productId,
                    orderId = orderId,
                    onSubmit = { _, _ -> customerNavController.popBackStack() },
                    onNavigateBack = { customerNavController.popBackStack() }
                )
            }
            composable(Screen.CustomerProfile.route) {
                CustomerProfilePlaceholder(navController = customerNavController)
            }
        }
    }
}

/**
 * ─── Root NavGraph ─────────────────────────────────────────────────────────
 */
@Composable
fun AgriConnectNavGraph(navController: NavHostController) {
    NavHost(
        navController = navController,
        startDestination = Screen.Splash.route,
    ) {
        // ─── Public ──────────────────────────────────────────────────────
        composable(Screen.Splash.route) { SplashScreen(navController) }
        composable(Screen.Landing.route) { LandingScreen(navController) }
        composable(Screen.Login.route) { LoginScreen(navController) }
        composable(Screen.FarmerRegister.route) { FarmerRegisterScreen(navController) }
        composable(Screen.CustomerRegister.route) { CustomerRegisterScreen(navController) }
        composable(
            route = Screen.OTPVerify.route,
            arguments = listOf(
                navArgument("userId") { type = NavType.StringType },
                navArgument("userType") { type = NavType.StringType },
            ),
        ) { backStackEntry ->
            val userId = backStackEntry.arguments?.getString("userId") ?: ""
            val userType = backStackEntry.arguments?.getString("userType") ?: ""
            OTPVerificationScreen(navController, userId, userType)
        }

        // ─── Shells with Bottom Nav ───────────────────────────────────────
        composable(Screen.FarmerHome.route)   { FarmerShell(navController) }
        composable(Screen.CustomerHome.route) { CustomerShell(navController) }
    }
}
