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

        final isDark = Theme.of(context).brightness == Brightness.dark;
        final cyan = AppTheme.primaryCyan;
        final darkBlue = AppTheme.primaryDarkBlue;

        // Tab data - icon only, no labels
        final tabs = [
          _TabData(
            icon: Icons.home_rounded,
            index: 0,
          ),
          _TabData(
            icon: Icons.search_rounded,
            index: 1,
          ),
          _TabData(
            icon: Icons.add_box_rounded,
            index: 2,
          ),
          _TabData(
            icon: Icons.person_rounded,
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
                    isDark: isDark,
                    cyan: cyan,
                    darkBlue: darkBlue,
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
  final int index;

  const _TabData({
    required this.icon,
    required this.index,
  });
}

class _CapsuleNavBar extends StatelessWidget {
  final List<_TabData> tabs;
  final int currentIndex;
  final ValueChanged<int> onTap;
  final bool isDark;
  final Color cyan;
  final Color darkBlue;

  const _CapsuleNavBar({
    required this.tabs,
    required this.currentIndex,
    required this.onTap,
    required this.isDark,
    required this.cyan,
    required this.darkBlue,
  });

  @override
  Widget build(BuildContext context) {
    const barHeight = 75.0; // ~75dp

    return Container(
      height: barHeight,
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(barHeight / 2),
        // Dark blue background
        color: const Color(0xFF0A1628), // dark navy blue
        border: Border.all(
          color: Colors.white.withOpacity(0.15), // light border
          width: 1.5,
        ),
        boxShadow: [
          BoxShadow(
            color: Colors.black.withOpacity(0.4),
            blurRadius: 24,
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
            child: _CapsuleTabButton(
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
    );
  }
}

class _CapsuleTabButton extends StatefulWidget {
  final _TabData tab;
  final bool isActive;
  final bool isDark;
  final Color cyan;
  final Color darkBlue;
  final VoidCallback onTap;

  const _CapsuleTabButton({
    required this.tab,
    required this.isActive,
    required this.isDark,
    required this.cyan,
    required this.darkBlue,
    required this.onTap,
  });

  @override
  State<_CapsuleTabButton> createState() => _CapsuleTabButtonState();
}

class _CapsuleTabButtonState extends State<_CapsuleTabButton> with SingleTickerProviderStateMixin {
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
    final cyan = widget.cyan;
    final darkBlue = widget.darkBlue;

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
            child: Container(
              height: 75,
              alignment: Alignment.center,
              child: isActive
                  ? _ActiveIcon(icon: widget.tab.icon, cyan: cyan)
                  : _InactiveIcon(icon: widget.tab.icon, darkBlue: darkBlue),
            ),
          );
        },
      ),
    );
  }
}

class _ActiveIcon extends StatelessWidget {
  final IconData icon;
  final Color cyan;

  const _ActiveIcon({
    required this.icon,
    required this.cyan,
  });

  @override
  Widget build(BuildContext context) {
    return Container(
      width: 56,
      height: 56,
      decoration: BoxDecoration(
        shape: BoxShape.circle,
        // Cyan gradient
        gradient: LinearGradient(
          begin: Alignment.topLeft,
          end: Alignment.bottomRight,
          colors: [
            cyan,
            Color.lerp(cyan, const Color(0xFF003650), 0.7)!,
          ],
        ),
        boxShadow: [
          // Cyan glow
          BoxShadow(
            color: cyan.withOpacity(0.5),
            blurRadius: 16,
            offset: const Offset(0, 4),
            spreadRadius: -2,
          ),
          BoxShadow(
            color: cyan.withOpacity(0.3),
            blurRadius: 28,
            offset: const Offset(0, 8),
            spreadRadius: -4,
          ),
        ],
      ),
      child: Center(
        child: Icon(
          icon,
          color: Colors.white,
          size: 28,
        ),
      ),
    );
  }
}

class _InactiveIcon extends StatelessWidget {
  final IconData icon;
  final Color darkBlue;

  const _InactiveIcon({
    required this.icon,
    required this.darkBlue,
  });

  @override
  Widget build(BuildContext context) {
    return Container(
      width: 52,
      height: 52,
      decoration: BoxDecoration(
        shape: BoxShape.circle,
        // Dark background
        color: Colors.black.withOpacity(0.4),
        border: Border.all(
          color: Colors.white.withOpacity(0.15), // light outline
          width: 1.5,
        ),
      ),
      child: Center(
        child: Icon(
          icon,
          color: Colors.white.withOpacity(0.6), // grey-white icon
          size: 26,
        ),
      ),
    );
  }
}