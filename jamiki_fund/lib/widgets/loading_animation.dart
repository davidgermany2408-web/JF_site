import 'package:flutter/material.dart';

class LoadingAnimation extends StatelessWidget {
  final String? message;
  final double? size;
  final Color? color;

  const LoadingAnimation({
    super.key,
    this.message,
    this.size,
    this.color,
  });

  @override
  Widget build(BuildContext context) {
    return Center(
      child: Column(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          SizedBox(
            width: size ?? 50,
            height: size ?? 50,
            child: CircularProgressIndicator(
              valueColor: AlwaysStoppedAnimation<Color>(
                color ?? Theme.of(context).primaryColor,
              ),
            ),
          ),
          if (message != null) ...[
            const SizedBox(height: 16),
            Text(
              message!,
              style: TextStyle(
                color: color ?? Theme.of(context).textTheme.bodyLarge?.color,
              ),
            ),
          ],
        ],
      ),
    );
  }
}



