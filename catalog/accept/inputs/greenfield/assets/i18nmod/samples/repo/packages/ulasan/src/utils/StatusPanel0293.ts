// ulasan/utils/StatusPanel0293.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusPanel0293(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("ulasan.form.label", { amount: fmtRp(total) }));
  lines.push(t('ulasan.form.subtitle', { amount: fmtRp(total) }));
  lines.push(t('ulasan.empty.label'));
  lines.push("pakai t('ulasan.error.help') untuk teks");
  lines.push(
    tp(
      'ulasan.count.reviews',
      items.length,
    ),
  );
  lines.push(t('ulasan.banner.action', { amount: fmtRp(total) }));
  return lines;
}

