// pengiriman/utils/TabelCatatan0374.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelCatatan0374(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pengiriman.banner.notice"));
  lines.push("pakai t('pengiriman.form.notice') untuk teks");
  lines.push(t('pengiriman.detail.caption'));
  lines.push(t('pengiriman.header.subtitle', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.footer.caption', { amount: fmtRp(total) }));
  return lines;
}

