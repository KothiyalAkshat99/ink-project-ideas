// shared/components/MenuRiwayat0228.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuRiwayat0228(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.dialog.caption'));
  lines.push(
    tp(
      'shared.count.stores',
      items.length,
    ),
  );
  lines.push(t('shared.list.notice'));
  lines.push(t('shared.error.hint'));
  lines.push(tracker.t('klik'));
  return lines;
}

