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

class _MainScreenState extends State<MainScreen> with TickerProviderStateMixin {
  int _currentIndex = 0;
  int _previousIndex = 0;
  final GlobalKey<FeedScreenState> _feedScreenKey = GlobalKey<FeedScreenState>();

  final List<Widget> _screens = [];

  // Animation controller for smooth tab indicator transition
  late final AnimationController _indicatorController;
  late Animation<double> _indicatorAnimation;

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

    _indicatorController = AnimationController(
      duration: const Duration(milliseconds: 250),
      vsync: this,
    );
    _indicatorAnimation = CurvedAnimation(
      parent: _indicatorController,
      curve: Curves.easeOutCubic,
    );
    _indicatorController.value = 1.0;
  }

  @override
  void dispose() {
    _indicatorController.dispose();
    SystemChrome.setEnabledSystemUIMode(SystemUiMode.edgeToEdge);
    super.dispose();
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

    // Store previous index for animation interpolation
    _previousIndex = _currentIndex;

    // Animate indicator to new position
    _indicatorController.forward(from: 0.0);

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

        final isDark = Theme.of(context).brightness == Brightness.dark;
        final cyan = AppTheme.primaryCyan;
        final darkBlue = AppTheme.primaryDarkBlue;

        // Tab data
        final tabs = [
          _TabData(
            icon: Icons.home_outlined,
            activeIcon: Icons.home_rounded,
            label: 'Главная',
            index: 0,
          ),
          _TabData(
            icon: Icons.search_outlined,
            activeIcon: Icons.search_rounded,
            label: 'Поиск',
            index: 1,
          ),
          _TabData(
            icon: Icons.add_box_outlined,
            activeIcon: Icons.add_box_rounded,
            label: 'Создать',
            index: 2,
          ),
          _TabData(
            icon: Icons.person_outline_rounded,
            activeIcon: Icons.person_rounded,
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
            extendBody: true,
            body: Padding(
              // Bottom padding so content doesn't hide under floating nav bar
              padding: EdgeInsets.only(
                bottom: 72.0 + 12.0 + MediaQuery.of(context).padding.bottom,
              ),
              child: AnimatedSwitcher(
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
            ),
            bottomNavigationBar: _LiquidGlassNavBar(
              tabs: tabs,
              currentIndex: _currentIndex,
              previousIndex: _previousIndex,
              onTap: _onTabSelected,
              indicatorAnimation: _indicatorAnimation,
              isDark: isDark,
              cyan: cyan,
              darkBlue: darkBlue,
            ),
          ),
        );
      },
    );
  }
}

class _TabData {
  final IconData icon;
  final IconData activeIcon;
  final String label;
  final int index;

  const _TabData({
    required this.icon,
    required this.activeIcon,
    required this.label,
    required this.index,
  });
}

class _LiquidGlassNavBar extends StatelessWidget {
  final List<_TabData> tabs;
  final int currentIndex;
  final int previousIndex;
  final ValueChanged<int> onTap;
  final Animation<double> indicatorAnimation;
  final bool isDark;
  final Color cyan;
  final Color darkBlue;

  const _LiquidGlassNavBar({
    required this.tabs,
    required this.currentIndex,
    required this.previousIndex,
    required this.onTap,
    required this.indicatorAnimation,
    required this.isDark,
    required this.cyan,
    required this.darkBlue,
  });

  @override
  Widget build(BuildContext context) {
    final barHeight = 72.0;
    final horizontalMargin = 16.0;
    final bottomMargin = 12.0;

    return SafeArea(
      top: false,
      bottom: true,
      child: Padding(
        padding: EdgeInsets.fromLTRB(horizontalMargin, 0, horizontalMargin, bottomMargin),
        child: AnimatedBuilder(
          animation: indicatorAnimation,
          builder: (context, _) {
            return Stack(
              clipBehavior: Clip.none,
              alignment: Alignment.bottomCenter,
              children: [
                // Main capsule background - ONLY backdrop blur, no solid color
                ClipRRect(
                  borderRadius: BorderRadius.circular(32),
                  child: BackdropFilter(
                    filter: ImageFilter.blur(sigmaX: 20, sigmaY: 20),
                    child: Container(
                      height: barHeight,
                      decoration: BoxDecoration(
                        borderRadius: BorderRadius.circular(32),
                        // No solid background - pure glass effect with border only
                        border: Border.all(
                          color: Colors.white.withOpacity(0.12),
                          width: 1,
                        ),
                        boxShadow: [
                          // Outer glow/shadow
                          BoxShadow(
                            color: Colors.black.withOpacity(isDark ? 0.35 : 0.18),
                            blurRadius: 32,
                            offset: const Offset(0, 12),
                            spreadRadius: -4,
                          ),
                          // Inner highlight (top edge)
                          BoxShadow(
                            color: Colors.white.withOpacity(isDark ? 0.06 : 0.12),
                            blurRadius: 0,
                            offset: const Offset(0, -1),
                            spreadRadius: 0,
                          ),
                          // Cyan subtle rim
                          BoxShadow(
                            color: cyan.withOpacity(0.08),
                            blurRadius: 20,
                            offset: const Offset(0, 4),
                          ),
                        ],
                      ),
                    ),
                  ),
                ),

                // Animated indicator (soft pill for active tab)
                AnimatedBuilder(
                  animation: indicatorAnimation,
                  builder: (context, _) {
                    return _AnimatedIndicator(
                      tabs: tabs,
                      currentIndex: currentIndex,
                      previousIndex: previousIndex,
                      progress: indicatorAnimation.value,
                      barHeight: barHeight,
                      cyan: cyan,
                      isDark: isDark,
                    );
                  },
                ),

                // Tab buttons row
                Row(
                  children: tabs.asMap().entries.map((entry) {
                    final index = entry.key;
                    final tab = entry.value;
                    final isActive = index == currentIndex;

                    return Expanded(
                      child: _GlassTabButton(
                        tab: tab,
                        isActive: isActive,
                        isDark: isDark,
                        cyan: cyan,
                        darkBlue: darkBlue,
                        onTap: () => onTap(index),
                      ),
                    );
                  }).toList(),
                ),
              ],
            );
          },
        ),
      ),
    );
  }
}

class _AnimatedIndicator extends StatelessWidget {
  final List<_TabData> tabs;
  final int currentIndex;
  final int previousIndex;
  final double progress;
  final double barHeight;
  final Color cyan;
  final bool isDark;

  const _AnimatedIndicator({
    required this.tabs,
    required this.currentIndex,
    required this.previousIndex,
    required this.progress,
    required this.barHeight,
    required this.cyan,
    required this.isDark,
  });

  @override
  Widget build(BuildContext context) {
    final screenWidth = MediaQuery.of(context).size.width;
    final horizontalMargin = 16.0;
    final availableWidth = screenWidth - 2 * horizontalMargin;
    final tabWidth = availableWidth / tabs.length;
    final indicatorWidth = tabWidth * 0.85;
    final indicatorHeight = barHeight - 20; // Internal padding 10px top+bottom (5-6px each side)

    // Calculate positions for previous and current tabs
    final startDx = (previousIndex + 0.5) * tabWidth - indicatorWidth / 2;
    final endDx = (currentIndex + 0.5) * tabWidth - indicatorWidth / 2;

    // Interpolate position
    final dx = lerpDouble(startDx, endDx, progress) ?? endDx;

    return Positioned(
      left: dx,
      top: 10, // Internal padding ~6px from top edge
      child: Container(
        width: indicatorWidth,
        height: indicatorHeight,
        decoration: BoxDecoration(
          borderRadius: BorderRadius.circular(24),
          // Soft pill - slightly lighter than capsule background
          color: Colors.white.withOpacity(isDark ? 0.10 : 0.08),
          border: Border.all(
            color: Colors.white.withOpacity(isDark ? 0.08 : 0.06),
            width: 0.5,
          ),
          boxShadow: [
            // Reduced glow by half: opacity 0.12 -> 0.06, blurRadius 16 -> 8
            BoxShadow(
              color: cyan.withOpacity(0.06),
              blurRadius: 8,
              offset: const Offset(0, 4),
              spreadRadius: -2,
            ),
            BoxShadow(
              color: Colors.white.withOpacity(isDark ? 0.05 : 0.08),
              blurRadius: 0,
              offset: const Offset(0, -1),
            ),
          ],
        ),
      ),
    );
  }
}

class _GlassTabButton extends StatefulWidget {
  final _TabData tab;
  final bool isActive;
  final bool isDark;
  final Color cyan;
  final Color darkBlue;
  final VoidCallback onTap;

  const _GlassTabButton({
    required this.tab,
    required this.isActive,
    required this.isDark,
    required this.cyan,
    required this.darkBlue,
    required this.onTap,
  });

  @override
  State<_GlassTabButton> createState() => _GlassTabButtonState();
}

class _GlassTabButtonState extends State<_GlassTabButton> with SingleTickerProviderStateMixin {
  late final AnimationController _pressController;
  late final Animation<double> _scaleAnimation;

  @override
  void initState() {
    super.initState();
    _pressController = AnimationController(
      duration: const Duration(milliseconds: 100),
      vsync: this,
    );
    _scaleAnimation = Tween<double>(begin: 1.0, end: 0.92).animate(
      CurvedAnimation(parent: _pressController, curve: Curves.easeOutCubic),
    );
  }

  @override
  void dispose() {
    _pressController.dispose();
    super.dispose();
  }

  void _onTapDown(TapDownDetails details) {
    _pressController.forward();
  }

  void _onTapUp(TapUpDetails details) {
    _pressController.reverse();
  }

  void _onTapCancel() {
    _pressController.reverse();
  }

  @override
  Widget build(BuildContext context) {
    final isActive = widget.isActive;
    final isDark = widget.isDark;
    final cyan = widget.cyan;
    final darkBlue = widget.darkBlue;

    // Colors
    final activeColor = cyan;
    final inactiveColor = isDark
        ? Colors.white.withOpacity(0.55)
        : darkBlue.withOpacity(0.55);
    final labelColor = isActive ? activeColor : inactiveColor;
    final iconColor = isActive ? activeColor : inactiveColor;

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
            child: SizedBox(
              height: 72,
              child: Column(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  // Icon
                  Icon(
                    isActive ? widget.tab.activeIcon : widget.tab.icon,
                    color: iconColor,
                    size: isActive ? 26 : 24,
                  ),
                  const SizedBox(height: 4),
                  // Label
                  Text(
                    widget.tab.label,
                    style: TextStyle(
                      fontSize: 11.5,
                      fontWeight: isActive ? FontWeight.w600 : FontWeight.w500,
                      color: labelColor,
                      height: 1.1,
                      letterSpacing: 0.2,
                    ),
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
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