import 'package:flutter/material.dart';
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

// Константа высоты нижнего меню (капсулы)
const double kBottomNavHeight = 76.0;
const double kBottomNavBottomMargin = 12.0;

class MainScreen extends StatefulWidget {
  const MainScreen({super.key});

  @override
  State<MainScreen> createState() => _MainScreenState();
}

class _MainScreenState extends State<MainScreen> with TickerProviderStateMixin {
  int _currentIndex = 0;
  final GlobalKey<FeedScreenState> _feedScreenKey = GlobalKey<FeedScreenState>();

  final List<Widget> _screens = [];

  @override
  void initState() {
    super.initState();
    _screens.addAll([
      FeedScreen(key: _feedScreenKey),
      const SearchScreen(),
      const CreateProjectScreen(),
      const ProfileScreen(),
    ]);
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

        final cyan = AppTheme.primaryCyan;

        // Tab data - icon + label
        final tabs = [
          _TabData(
            icon: Icons.home_rounded,
            label: 'Главная',
            index: 0,
          ),
          _TabData(
            icon: Icons.search_rounded,
            label: 'Поиск',
            index: 1,
          ),
          _TabData(
            icon: Icons.add_box_rounded,
            label: 'Создать',
            index: 2,
          ),
          _TabData(
            icon: Icons.person_rounded,
            label: 'Профиль',
            index: 3,
          ),
        ];

        return PopScope(
          canPop: false,
          onPopInvoked: (didPop) async {
            if (didPop) return;
          },
          child: Scaffold(
            appBar: null,
            extendBody: false,
            backgroundColor: const Color(0xFF001B2B),
            body: Stack(
              children: [
                // Feed takes full screen (status bar to nav bar)
                AnimatedSwitcher(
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
                // Floating capsule nav bar at bottom (overlay, not bottomNavigationBar)
                Positioned(
                  left: 12,
                  right: 12,
                  bottom: 12 + MediaQuery.of(context).padding.bottom,
                  child: _CapsuleNavBar(
                    tabs: tabs,
                    currentIndex: _currentIndex,
                    onTap: _onTabSelected,
                    cyan: cyan,
                  ),
                ),
              ],
            ),
          ),
        );
      },
    );
  }
}

class _TabData {
  final IconData icon;
  final String label;
  final int index;

  const _TabData({
    required this.icon,
    required this.label,
    required this.index,
  });
}

class _CapsuleNavBar extends StatelessWidget {
  final List<_TabData> tabs;
  final int currentIndex;
  final ValueChanged<int> onTap;
  final Color cyan;

  const _CapsuleNavBar({
    required this.tabs,
    required this.currentIndex,
    required this.onTap,
    required this.cyan,
  });

  @override
  Widget build(BuildContext context) {
    const barHeight = 76.0;
    const borderRadius = 32.0;

    return ClipRRect(
      borderRadius: BorderRadius.circular(borderRadius),
      child: BackdropFilter(
        filter: ImageFilter.blur(sigmaX: 20, sigmaY: 20),
        child: AnimatedContainer(
          duration: const Duration(milliseconds: 200),
          curve: Curves.easeOutCubic,
          height: barHeight,
          decoration: BoxDecoration(
            borderRadius: BorderRadius.circular(borderRadius),
            color: const Color(0xFF1C1C1E).withOpacity(0.75),
            border: Border.all(
              color: Colors.white.withOpacity(0.12),
              width: 1.0,
            ),
            boxShadow: [
              BoxShadow(
                color: Colors.black.withOpacity(0.3),
                blurRadius: 20,
                offset: const Offset(0, 8),
                spreadRadius: -4,
              ),
            ],
          ),
          child: Row(
            children: tabs.asMap().entries.map((entry) {
              final index = entry.key;
              final tab = entry.value;
              final isActive = index == currentIndex;

              return Expanded(
                child: _TelegramTabButton(
                  tab: tab,
                  isActive: isActive,
                  cyan: cyan,
                  onTap: () => onTap(index),
                ),
              );
            }).toList(),
          ),
        ),
      ),
    );
  }
}

class _TelegramTabButton extends StatefulWidget {
  final _TabData tab;
  final bool isActive;
  final Color cyan;
  final VoidCallback onTap;

  const _TelegramTabButton({
    required this.tab,
    required this.isActive,
    required this.cyan,
    required this.onTap,
  });

  @override
  State<_TelegramTabButton> createState() => _TelegramTabButtonState();
}

class _TelegramTabButtonState extends State<_TelegramTabButton>
    with SingleTickerProviderStateMixin {
  late final AnimationController _controller;
  late final Animation<double> _scaleAnimation;

  @override
  void initState() {
    super.initState();
    _controller = AnimationController(
      duration: const Duration(milliseconds: 100),
      vsync: this,
    );
    _scaleAnimation = Tween<double>(begin: 1.0, end: 0.94).animate(
      CurvedAnimation(parent: _controller, curve: Curves.easeOutCubic),
    );
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  void _onTapDown(TapDownDetails details) => _controller.forward();
  void _onTapUp(TapUpDetails details) => _controller.reverse();
  void _onTapCancel() => _controller.reverse();

  @override
  Widget build(BuildContext context) {
    return GestureDetector(
      onTapDown: _onTapDown,
      onTapUp: _onTapUp,
      onTapCancel: _onTapCancel,
      onTap: widget.onTap,
      behavior: HitTestBehavior.opaque,
      child: AnimatedBuilder(
        animation: _scaleAnimation,
        builder: (context, child) {
          return Transform.scale(
            scale: _scaleAnimation.value,
            child: AnimatedContainer(
              duration: const Duration(milliseconds: 200),
              curve: Curves.easeOutCubic,
              alignment: Alignment.center,
              height: 76,
              decoration: widget.isActive
                  ? BoxDecoration(
                      borderRadius: BorderRadius.circular(24),
                      color: Colors.white.withOpacity(0.12),
                    )
                  : null,
              child: Column(
                mainAxisSize: MainAxisSize.min,
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  Icon(
                    widget.tab.icon,
                    color: widget.isActive
                        ? widget.cyan
                        : Colors.white.withOpacity(0.85),
                    size: 26,
                  ),
                  const SizedBox(height: 4),
                  Text(
                    widget.tab.label,
                    style: TextStyle(
                      color: widget.isActive
                          ? widget.cyan
                          : Colors.white.withOpacity(0.85),
                      fontSize: 11,
                      fontWeight: FontWeight.w500,
                    ),
                  ),
                ],
              ),
            ),
          );
        },
      ),
    );
  }
}