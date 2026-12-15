// pengiriman/utils/KesalahanRingkasan0362.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanRingkasan0362(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pengiriman.summary.title"));
  lines.push(t('pengiriman.footer.hint'));
  lines.push("pakai t('pengiriman.error.title') untuk teks");
  return lines;
}

