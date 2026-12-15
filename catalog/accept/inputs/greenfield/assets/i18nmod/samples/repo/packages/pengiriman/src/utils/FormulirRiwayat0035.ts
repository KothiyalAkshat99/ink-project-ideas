// pengiriman/utils/FormulirRiwayat0035.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirRiwayat0035(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('pengiriman.error.caption') untuk teks");
  lines.push(t('pengiriman.footer.action'));
  lines.push(t('pengiriman.detail.caption'));
  lines.push(t('pengiriman.empty.hint', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.banner.label'));
  lines.push(t('pengiriman.detail.help', { amount: fmtRp(total) }));
  return lines;
}

