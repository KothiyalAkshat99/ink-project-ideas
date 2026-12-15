// promo/utils/KosongKesalahan0218.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongKesalahan0218(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.banner.cta'));
  lines.push(t('promo.header.cta'));
  lines.push(t ('promo.summary.title'));
  lines.push("pakai t('promo.footer.subtitle') untuk teks");
  return lines;
}

