// pengiriman/components/PilihanCatatan0240.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanCatatan0240(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('pengiriman.header.cta') untuk teks");
  lines.push("pakai t('pengiriman.footer.help') untuk teks");
  lines.push(t('pengiriman.footer.help', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t("pengiriman.detail.note"));
  return lines;
}

