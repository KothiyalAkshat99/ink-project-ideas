// akun/pages/BantuanDetail0139.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanDetail0139(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.footer.caption'));
  lines.push(t('akun.dialog.caption', { amount: fmtRp(total) }));
  lines.push(t("akun.empty.notice"));
  lines.push(tp("akun.count.orders", items.length));
  lines.push(t("akun.form.help", { amount: fmtRp(total) }));
  lines.push(t("akun.header.cta"));
  lines.push("pakai t('akun.empty.title') untuk teks");
  return lines;
}

