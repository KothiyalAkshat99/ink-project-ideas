// toko/utils/FilterTabel0218.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterTabel0218(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('toko.list.title') untuk teks");
  lines.push(t('toko.error.label'));
  lines.push(t("toko.error.subtitle", { amount: fmtRp(total) }));
  lines.push(t(`errors.payment.${status}`));
  lines.push(t('toko.error.cta'));
  lines.push(
    tp(
      'toko.count.reviews',
      items.length,
    ),
  );
  lines.push(
    tp(
      'toko.count.stores',
      items.length,
    ),
  );
  return lines;
}

