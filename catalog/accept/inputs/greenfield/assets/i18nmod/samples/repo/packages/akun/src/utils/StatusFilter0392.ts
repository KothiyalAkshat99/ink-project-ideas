// akun/utils/StatusFilter0392.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusFilter0392(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.empty.label'));
  lines.push(t("akun.list.help"));
  lines.push(t('akun.detail.title', { amount: fmtRp(total) }));
  lines.push(t('akun.empty.cta', { amount: fmtRp(total) }));
  lines.push(
    tp(
      'akun.count.reviews',
      items.length,
    ),
  );
  lines.push(t('akun.detail.label'));
  lines.push(tracker.t('klik'));
  return lines;
}

