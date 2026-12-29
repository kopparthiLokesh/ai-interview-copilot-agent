"""DSA reference implementations (Python) — the patterns the question bank asks about.

Each function states its time/space complexity; tests in tests/test_new_modules.py.
"""
import heapq
from collections import deque


def binary_search(nums: list[int], target: int) -> int:
    """Index of target in sorted nums, else -1. O(log n) time, O(1) space."""
    lo, hi = 0, len(nums) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if nums[mid] == target:
            return mid
        if nums[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1


def bfs(graph: dict, start) -> list:
    """Breadth-first order from start. O(V+E) time, O(V) space."""
    seen, order, queue = {start}, [], deque([start])
    while queue:
        node = queue.popleft()
        order.append(node)
        for nxt in graph.get(node, []):
            if nxt not in seen:
                seen.add(nxt)
                queue.append(nxt)
    return order


def dfs(graph: dict, start) -> list:
    """Depth-first order (iterative) from start. O(V+E) time, O(V) space."""
    seen, order, stack = set(), [], [start]
    while stack:
        node = stack.pop()
        if node in seen:
            continue
        seen.add(node)
        order.append(node)
        stack.extend(reversed(graph.get(node, [])))
    return order


def top_k(nums: list[int], k: int) -> list[int]:
    """k largest values, descending, via min-heap. O(n log k) time, O(k) space."""
    if k <= 0:
        return []
    heap: list[int] = []
    for n in nums:
        heapq.heappush(heap, n)
        if len(heap) > k:
            heapq.heappop(heap)
    return sorted(heap, reverse=True)


def coin_change(coins: list[int], amount: int) -> int:
    """Fewest coins for amount (DP), -1 if impossible. O(amount*len(coins))."""
    inf = amount + 1
    dp = [0] + [inf] * amount
    for a in range(1, amount + 1):
        for c in coins:
            if c <= a:
                dp[a] = min(dp[a], dp[a - c] + 1)
    return dp[amount] if dp[amount] != inf else -1


def longest_unique_substring(s: str) -> int:
    """Sliding window + set. O(n) time, O(min(n, alphabet)) space."""
    seen, left, best = set(), 0, 0
    for right, ch in enumerate(s):
        while ch in seen:
            seen.remove(s[left])
            left += 1
        seen.add(ch)
        best = max(best, right - left + 1)
    return best


def two_sum(nums: list[int], target: int) -> tuple[int, int] | None:
    """Hash-map one pass. O(n) time, O(n) space."""
    seen = {}
    for i, n in enumerate(nums):
        if target - n in seen:
            return seen[target - n], i
        seen[n] = i
    return None
