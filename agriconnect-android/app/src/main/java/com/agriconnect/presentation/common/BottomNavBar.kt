package com.agriconnect.presentation.common

import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.unit.dp
import androidx.navigation.NavController
import androidx.navigation.compose.currentBackStackEntryAsState
import com.agriconnect.presentation.navigation.Screen

data class BottomNavItem(
    val title: String,
    val icon: ImageVector,
    val route: String,
)

@Composable
fun AgriBottomNavBar(
    navController: NavController,
    items: List<BottomNavItem>,
    modifier: Modifier = Modifier,
) {
    val navBackStackEntry = navController.currentBackStackEntryAsState()
    val currentRoute = navBackStackEntry.value?.destination?.route

    NavigationBar(
        modifier = modifier,
        containerColor = MaterialTheme.colorScheme.surface,
        contentColor = MaterialTheme.colorScheme.onSurface,
        tonalElevation = 8.dp,
    ) {
        items.forEach { item ->
            val selected = currentRoute == item.route || 
                           (currentRoute?.startsWith(item.route) == true && item.route != Screen.CustomerHome.route)
            
            NavigationBarItem(
                selected = selected,
                onClick = {
                    if (!selected) {
                        navController.navigate(item.route) {
                            popUpTo(navController.graph.startDestinationId) { saveState = true }
                            launchSingleTop = true
                            restoreState = true
                        }
                    }
                },
                icon = { Icon(imageVector = item.icon, contentDescription = item.title) },
                label = { Text(item.title) },
                colors = NavigationBarItemDefaults.colors(
                    selectedIconColor = MaterialTheme.colorScheme.onPrimaryContainer,
                    unselectedIconColor = MaterialTheme.colorScheme.onSurfaceVariant,
                    selectedTextColor = MaterialTheme.colorScheme.primary,
                    unselectedTextColor = MaterialTheme.colorScheme.onSurfaceVariant,
                    indicatorColor = MaterialTheme.colorScheme.primaryContainer,
                )
            )
        }
    }
}

// ─── Default Nav Items ───────────────────────────────────────────────────
val CustomerNavItems = listOf(
    BottomNavItem("Home", Icons.Default.Home, Screen.CustomerHome.route),
    BottomNavItem("Orders", Icons.Default.List, Screen.OrderHistory.route),
    BottomNavItem("Cart", Icons.Default.ShoppingCart, Screen.Cart.route),
    BottomNavItem("Profile", Icons.Default.Person, Screen.CustomerProfile.route),
)

val FarmerNavItems = listOf(
    BottomNavItem("Dashboard", Icons.Default.Dashboard, Screen.FarmerHome.route),
    BottomNavItem("Products", Icons.Default.Inventory, Screen.FarmerProducts.route),
    BottomNavItem("Orders", Icons.Default.List, Screen.FarmerOrders.route),
    BottomNavItem("Profile", Icons.Default.Person, Screen.FarmerProfile.route),
)
