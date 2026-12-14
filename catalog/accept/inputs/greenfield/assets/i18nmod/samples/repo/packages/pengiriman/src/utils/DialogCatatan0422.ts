// pengiriman/utils/DialogCatatan0422.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogCatatan0422(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.error.subtitle'));
  lines.push(t("pengiriman.header.title"));
  lines.push(t('pengiriman.list.help'));
  lines.push(t('pengiriman.list.help', { amount: fmtRp(total) }));
  lines.push("pakai t('pengiriman.footer.label') untuk teks");
  return lines;
}

