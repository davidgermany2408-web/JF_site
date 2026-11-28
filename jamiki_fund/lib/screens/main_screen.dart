import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'dart:ui';
import 'package:provider/provider.dart';
import '../providers/auth_provider.dart';
import '../providers/project_provider.dart';
import '../theme/app_theme.dart';
import 'feed_screen.dart';
import 'search_screen.dart';
import 'create_project_screen.dart';
import 'profile_screen.dart';
import 'login_screen.dart';

class MainScreen extends StatefulWidget {
  const MainScreen({super.key});

  @override
  State<MainScreen> createState() => _MainScreenState();
}

class _MainScreenState extends State<MainScreen> {
  int _currentIndex = 0;
  final GlobalKey<FeedScreenState> _feedScreenKey = GlobalKey<FeedScreenState>();

  final List<Widget> _screens = [];

  @override
  void initState() {
    super.initState();
    SystemChrome.setEnabledSystemUIMode(SystemUiMode.immersiveSticky);
    _screens.addAll([
      FeedScreen(key: _feedScreenKey),
      const SearchScreen(),
      const CreateProjectScreen(),
      const ProfileScreen(),
    ]);
  }

  @override
  void dispose() {
    SystemChrome.setEnabledSystemUIMode(SystemUiMode.edgeToEdge);
    super.dispose();
  }

  Widget _buildNavItem({
    required IconData icon,
    required int index,
    required VoidCallback onTap,
  }) {
    final bool isSelected = _currentIndex == index;
    final isDark = Theme.of(context).brightness == Brightness.dark;

    return Expanded(
      child: GestureDetector(
        onTap: onTap,
        behavior: HitTestBehavior.opaque,
        child: AnimatedContainer(
          duration: const Duration(milliseconds: 220),
          curve: Curves.easeOutCubic,
          margin: const EdgeInsets.symmetric(horizontal: 6),
          padding: EdgeInsets.symmetric(
            vertical: isSelected ? 10 : 12,
            horizontal: isSelected ? 2 : 0,
          ),
          decoration: BoxDecoration(
            gradient: isSelected ? AppTheme.primaryGradient : null,
            color: isSelected
                ? null
                : (isDark ? Colors.white.withOpacity(0.05) : Colors.black.withOpacity(0.03)),
            borderRadius: BorderRadius.circular(isSelected ? 22 : 20),
            border: Border.all(
              color: isSelected
                  ? (isDark ? Colors.white.withOpacity(0.22) : AppTheme.primaryCyan.withOpacity(0.3))
                  : (isDark ? Colors.white.withOpacity(0.08) : Colors.black.withOpacity(0.05)),
            ),
            boxShadow: isSelected
                ? [
                    BoxShadow(
                      color: AppTheme.primaryCyan.withOpacity(0.30),
                      blurRadius: 20,
                      offset: const Offset(0, 8),
                    ),
                  ]
                : null,
          ),
          child: AnimatedScale(
            duration: const Duration(milliseconds: 220),
            curve: Curves.easeOutBack,
            scale: isSelected ? 1.12 : 1,
            child: Icon(
              icon,
              color: isSelected
                  ? Colors.white
                  : (isDark ? Colors.white70 : AppTheme.primaryDarkBlue.withOpacity(0.7)),
              size: isSelected ? 30 : 24,
            ),
          ),
        ),
      ),
    );
  }

  void _onTabSelected(int index) {
    if (_currentIndex == 0 && index != 0) {
      _feedScreenKey.currentState?.pauseAllVideos();
    }
    if (index == 0 && _currentIndex != 0) {
      WidgetsBinding.instance.addPostFrameCallback((_) {
        _feedScreenKey.currentState?.resumeCurrentVideo();
      });
    }
    setState(() {
      _currentIndex = index;
    });
  }

  @override
  Widget build(BuildContext context) {
    return Consumer2<AuthProvider, ProjectProvider>(
      builder: (context, authProvider, projectProvider, child) {
        // Если пользователь не авторизован, показываем экран входа
        if (!authProvider.isAuthenticated) {
          return const LoginScreen();
        }

        return PopScope(
          canPop: false, // Предотвращаем выход из приложения при нажатии кнопки назад
          onPopInvoked: (didPop) async {
            if (didPop) return;
            // Просто игнорируем нажатие кнопки назад - не выходим из приложения и не выходим из аккаунта
          },
          child: Scaffold(
            appBar: null, // Убираем AppBar чтобы не было стрелки назад
            extendBody: true,
            body: AnimatedSwitcher(
              duration: const Duration(milliseconds: 260),
              switchInCurve: Curves.easeOutCubic,
              switchOutCurve: Curves.easeInCubic,
              transitionBuilder: (child, animation) {
                final offsetAnimation = Tween<Offset>(
                  begin: const Offset(0.04, 0),
                  end: Offset.zero,
                ).animate(animation);

                return FadeTransition(
                  opacity: animation,
                  child: SlideTransition(
                    position: offsetAnimation,
                    child: child,
                  ),
                );
              },
              child: KeyedSubtree(
                key: ValueKey<int>(_currentIndex),
                child: IndexedStack(
                  index: _currentIndex,
                  children: _screens,
                ),
              ),
            ),
            bottomNavigationBar: SafeArea(
              top: false,
              minimum: const EdgeInsets.fromLTRB(12, 0, 12, 8),
              child: ClipRRect(
                borderRadius: BorderRadius.circular(28),
                child: BackdropFilter(
                  filter: ImageFilter.blur(sigmaX: 18, sigmaY: 18),
                  child: Container(
                    padding: const EdgeInsets.all(10),
                    decoration: BoxDecoration(
                      color: Theme.of(context).bottomNavigationBarTheme.backgroundColor?.withOpacity(0.95)
                          ?? Theme.of(context).scaffoldBackgroundColor.withOpacity(0.95),
                      borderRadius: BorderRadius.circular(28),
                      border: Border.all(
                        color: Theme.of(context).brightness == Brightness.dark
                            ? Colors.white.withOpacity(0.12)
                            : Colors.black.withOpacity(0.08),
                      ),
                      boxShadow: [
                        BoxShadow(
                          color: Theme.of(context).brightness == Brightness.dark
                              ? Colors.black.withOpacity(0.22)
                              : Colors.black.withOpacity(0.1),
                          blurRadius: 26,
                          offset: const Offset(0, 10),
                        ),
                        BoxShadow(
                          color: AppTheme.primaryCyan.withOpacity(0.10),
                          blurRadius: 14,
                          offset: const Offset(0, 2),
                        ),
                      ],
                    ),
                    child: Row(
                      children: [
                        _buildNavItem(
                          icon: _currentIndex == 0 ? Icons.home_rounded : Icons.home_outlined,
                          index: 0,
                          onTap: () => _onTabSelected(0),
                        ),
                        _buildNavItem(
                          icon: _currentIndex == 1 ? Icons.search_rounded : Icons.search_outlined,
                          index: 1,
                          onTap: () => _onTabSelected(1),
                        ),
                        _buildNavItem(
                          icon: _currentIndex == 2 ? Icons.add_box_rounded : Icons.add_box_outlined,
                          index: 2,
                          onTap: () => _onTabSelected(2),
                        ),
                        _buildNavItem(
                          icon: _currentIndex == 3 ? Icons.person_rounded : Icons.person_outline_rounded,
                          index: 3,
                          onTap: () => _onTabSelected(3),
                        ),
                      ],
                    ),
                  ),
                ),
              ),
            ),
          ),
        );
      },
    );
  }
}