// akun/utils/RingkasanCatatan0380.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanCatatan0380(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.form.subtitle'));
  lines.push(t('akun.footer.label'));
  lines.push(t("akun.dialog.title"));
  lines.push(t('akun.banner.subtitle', { amount: fmtRp(total) }));
  lines.push(tp('akun.count.orders', items.length));
  lines.push("pakai t('akun.detail.subtitle') untuk teks");
  lines.push(t("akun.banner.action"));
  return lines;
}

