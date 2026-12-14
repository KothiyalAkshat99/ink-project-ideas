// toko/components/PanelBantuan0318.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelBantuan0318(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('toko.error.help') untuk teks");
  lines.push(t("toko.empty.action"));
  lines.push(t('toko.empty.notice', { amount: fmtRp(total) }));
  lines.push(t('toko.dialog.subtitle', { amount: fmtRp(total) }));
  lines.push(t('toko.error.note'));
  return lines;
}

